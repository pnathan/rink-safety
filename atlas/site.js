const assert=condition=>{if(!condition)throw new Error('Inconsistent research tables');};
const csv=name=>{
 const [cols,...rows]=source[name].trim().split(/\r?\n/).map(s=>s.split(','));
 return rows.map(r=>{
  assert(r.length===cols.length);
  return Object.fromEntries(cols.map((k,i)=>[k,r[i]!==''&&Number.isFinite(+r[i])?+r[i]:r[i]]));
 });
};
const indexByKey=x=>new Map(x.map(r=>[r.key,r]));
const current=indexByKey(csv('rotation-summary')),previous=indexByKey(csv('comparison'));
const extra=new Map(source.supplement.trim().split('\n').map(r=>r.split('\t')).map(([id,type,m,h])=>[id,{mass:+m,h:+h,origin:type==='youth'&&id!=='A302'?'listed':'assumed'}]));
const list=source.inventory.map(r=>{
 const q=current.get(r.key),b=previous.get(r.key);
 assert(q&&q.omega>0&&q.twist_g>0&&q.straight_g>0);
 assert(r.kind<0?extra.has(r.key):!!b);
 if(b)assert(Math.abs(q.g-b.g_median)<.05);
 const {name,sport,key,evidence,url,mass,h,origin}=r;
 return {name,sport,key,evidence,url,mass,h,origin,...extra.get(key),...q,profile:b?.profile,drop:b?.drop_mid,dropLow:b?.drop_low,dropHigh:b?.drop_high,second:b?.two_speed_drop_g};
});
assert(list.length===943);
const db={list,checks:csv('angular-check'),lab:csv('bench-audit')};
const $=id=>document.getElementById(id), esc=x=>String(x).replaceAll('&','&amp;').replaceAll('<','&lt;').replaceAll('>','&gt;').replaceAll('"','&quot;');
const byKey=new Map(db.list.map(r=>[r.key,r]));
const pin=new Set(), fmt=x=>Math.round(x).toLocaleString('en-US'),fixed=x=>x.toFixed(1);
const special=r=>!['transfer','rear'].includes(r.group);
const type=r=>({youth:'Youth · adult-load proxy',soft:'Generic soft pad',uncovered:'Uncovered rear',unspecified:'Unspecified rigid shell',rear:'Rear fit',transfer:'Transferred estimate'})[r.group];
const warning=r=>special(r)?'<p class="warn">Hypothetical adult load only · '+type(r)+'. Excluded from adult comparisons.'+(r.overruns?' Assumed pad thickness exhausted in '+r.overruns+' of 16 cases.':'')+'</p>':'';
const table=(head,rows)=>'<div class="scroll"><table><thead><tr>'+head.map(v=>'<th>'+v+'</th>').join('')+'</tr></thead><tbody>'+rows.map(row=>'<tr>'+row.map(x=>'<td>'+x+'</td>').join('')+'</tr>').join('')+'</tbody></table></div>';
for(const sport of [...new Set(db.list.map(r=>r.sport))].sort())$('sport').add(new Option(sport,sport));
for(const r of [...db.list].sort((a,b)=>a.name.localeCompare(b.name)))$('pick').add(new Option(r.name+' · '+r.key,r.key));
const scenarios = {
 straight: {
  label: 'Straight fall',
  description: 'No imposed twist. The body hits hardwood first, then the rear of the head contacts the floor.',
  basis: 'Individual hardwood run · draw 1 · fixed interface. Changes are against the uncovered rear case.',
  fields: ['straight_g', 'straight_alpha', 'straight_omega']
 },
 twist: {
  label: 'Twisting fall',
  description: 'The model applies a twist before contact. The rotating torso and neck change how the head reaches the floor.',
  basis: 'Individual hardwood run · draw 1 · fixed interface with imposed twist. Changes are against the uncovered rear case.',
  fields: ['twist_g', 'twist_alpha', 'twist_omega']
 },
 slide: {
  label: 'Sliding layer',
  description: 'After rear contact, a hypothetical interface can slide tangentially until its 12 mm travel is used.',
  basis: 'Sliding medians versus fixed medians across eight matched straight and twisting falls. The 12 mm layer is an assumed interface, independent of the product design.',
  fields: ['slip_g', 'slip_alpha', 'slip_omega']
 },
 drop: {
  label: 'Isolated drop',
  description: 'An isolated head drops 1.7272 m and reaches about 5.82 m/s before rear contact with rigid support.',
  basis: 'Isolated drop estimates use a separate linear contact model. The reported range comes from a parameter sweep. Angular outputs are unavailable. Transfers retain their earlier drop estimates.',
  fields: ['drop']
 }
};
const metrics = ['Linear · g', 'Angular acceleration · rad/s²', 'Angular speed · rad/s'];
const bare = db.list.find(r => r.group === 'uncovered');
let selectedScenario = 'straight';
let filtered = [], limit = 12;

function scenarioValues(r) {
 const {fields} = scenarios[selectedScenario];
 return fields.map((field, i) => {
  const value = r[field];
  if (!Number.isFinite(value)) return {value: null, change: null};
  const reference = selectedScenario === 'slide' ? (!special(r) ? r[['g','alpha','omega'][i]] : null) : bare[field];
  const change = !special(r) && reference ? 100 * (value / reference - 1) : null;
  return {value, change};
 });
}

function changeText(change) {
 if (change == null) return '';
 return (change > 0 ? '+' : change < 0 ? '−' : '') + fixed(Math.abs(change)) + '%';
}

function displayValue(value, i) {
 return value == null ? '—' : i === 1 ? fmt(value) : fixed(value);
}

function scenarioNote(r) {
 if (selectedScenario === 'drop') {
  if (!r.drop) return 'No isolated-drop estimate for this record.';
  return 'Parameter range ' + fixed(r.dropLow) + '–' + fixed(r.dropHigh) + ' g.' +
   (r.second ? ' Alternative two-speed fit: ' + fixed(r.second) + ' g.' : '');
 }
 if (selectedScenario === 'slide') {
  if (r === bare) return 'No rear interface. Both configurations use bare contact.';
  return 'Median travel used: ' + fixed(r.travel_mm) + ' of 12 mm.';
 }
 if (r === bare) return 'Reference case for the modeled change in peak head motion.';
 const other = selectedScenario === 'straight' ? 'twist' : 'straight';
 return 'Same record in the ' + scenarios[other].label.toLowerCase() + ': ' +
  fixed(r[other+'_g']) + ' g · ' + fmt(r[other+'_alpha']) + ' rad/s² · ' + fixed(r[other+'_omega']) + ' rad/s.';
}

function card(r) {
 const link = r.url ? '<a href="'+esc(r.url)+'" target="_blank" rel="noreferrer">Source record ↗</a>' : 'No product source';
 const action = special(r) ? '<button data-view="'+r.key+'">Inspect</button>' :
  '<button data-pin="'+r.key+'" aria-pressed="'+pin.has(r.key)+'" class="'+(pin.has(r.key)?'active':'')+'">'+(pin.has(r.key)?'Remove':'+ Compare')+'</button>';
 const values = scenarioValues(r).map(({value,change}, i) =>
  '<div class="result-metric"><small>'+metrics[i]+'</small><strong>'+displayValue(value,i)+'</strong>'+
  (change == null ? '' : '<small class="change">'+changeText(change)+'</small>')+'</div>').join('');
 return '<article><div class="row'+(selectedScenario === 'drop'?' drop-row':'')+'"><div><small>'+esc(r.sport)+' · '+r.key+'</small><h3>'+esc(r.name)+'</h3><small class="tags">'+type(r)+'</small></div>'+
  values+action+'</div>'+warning(r)+'<p class="scenario-note">'+scenarioNote(r)+'</p><details><summary>Evidence and assumptions</summary>'+
  '<p>'+esc(r.evidence)+' · '+(r.profile!=null?'Profile '+r.profile+' · ':'')+r.mass+' g mass ('+esc(r.origin)+') · '+r.h+' mm assumed clearance.</p>'+
  '<div class="line"><button data-view="'+r.key+'">View rotation ↓</button>'+link+'</div></details></article>';
}

function comparisonCell({value, change}, i) {
 return displayValue(value,i)+(change == null?'':' <small class="change">'+changeText(change)+'</small>');
}

function render() {
 const term=$('query').value.toLowerCase().trim(),sport=$('sport').value,group=$('group').value,k=$('sort').value;
 const scenario = scenarios[selectedScenario];
 const sortField = scenario.fields[['g','alpha','omega'].indexOf(k)];
 $('result-title').textContent = scenario.label;
 $('result-description').textContent = scenario.basis;
 filtered=db.list.filter(r=>(!term||(r.name+' '+r.key).toLowerCase().includes(term))&&(!sport||sport===r.sport)&&(!group||(group==='extra'?special(r):r.group===group)));
 if(k==='name') filtered.sort((a,b)=>a.name.localeCompare(b.name));
 if(sortField) filtered.sort((a,b)=>{
  if(special(a) || special(b)) return Number(special(a))-Number(special(b));
  return (a[sortField] ?? Infinity)-(b[sortField] ?? Infinity);
 });
 $('count').textContent=filtered.length+' records · '+filtered.filter(special).length+' hypothetical · '+scenario.label;
 $('cards').innerHTML=filtered.slice(0,limit).map(card).join('')||'<p>No matches. Choose All 943 to clear filters.</p>';
 $('more').hidden=filtered.length<=limit;
 $('tray').hidden=!pin.size;
 $('tray').innerHTML='<div class="line"><h3>Comparison · '+scenario.label+'</h3><button id="clear">Clear</button></div>'+
  table(['Model',...metrics.slice(0,scenario.fields.length)],[...pin].map(id=>{
   const r=byKey.get(id);
   return [esc(r.name)+' · '+id,...scenarioValues(r).map(comparisonCell)];
  }));
 for(const b of document.querySelectorAll('[data-pin]'))b.disabled=pin.size>=4&&!pin.has(b.dataset.pin);
}

function selectScenario(key) {
 selectedScenario = key;
 $('results-scenario').value = key;
 for (const option of $('sort').options) {
  option.disabled = key === 'drop' && ['alpha','omega'].includes(option.value);
 }
 if ($('sort').selectedOptions[0].disabled) $('sort').value = 'key';
 render();
}
function view(group='',sport='',term=''){
 $('group').value=group;$('sport').value=sport;$('query').value=term;limit=12;render();
}
$('all').onclick=()=>view();$('skate').onclick=()=>view('','Skate & scooter');$('bauer').onclick=()=>view('','','RE-AKT');$('direct').onclick=()=>view('rear');
$('query').oninput=()=>view('','',$('query').value);
for(const id of ['sport','group','sort'])$(id).onchange=()=>{if(id==='sport'&&$('sport').value)$('group').value='';limit=12;render()};
$('more').onclick=()=>{limit+=50;render()};
$('results').onclick=e=>{
 const {pin:id,view:v}=e.target.dataset;
 if(id){pin.has(id)?pin.delete(id):pin.add(id);render();document.querySelector('[data-pin="'+id+'"]')?.focus()}
 if(e.target.id==='clear'){pin.clear();render()}
 if(v){$('pick').value=v;plot();location.hash='rotation';$('rotation').scrollIntoView()}
};
$('download').onclick=()=>{
 const keys=Object.keys(db.list[0]);
 const quote=x=>'"'+String(x??'').replaceAll('"','""')+'"';
 const rows=filtered.map(r=>keys.map(k=>quote(r[k])).join(','));
 const a=document.createElement('a');
 a.href=URL.createObjectURL(new Blob([[keys.join(','),...rows].join('\n')],{type:'text/csv'}));
 a.download='rink-results.csv';a.click();setTimeout(()=>URL.revokeObjectURL(a.href),2000);
};
function plot(){
 const r=byKey.get($('pick').value);
 const graph=[['g','Linear · g'],['alpha','Angular · rad/s²'],['omega','Angular speed · rad/s']].map(([key,title])=>{
  const a=r[key],b=r['slip_'+key],max=Math.max(a,b);
  const bar=(x,css)=>'<div class="track"><div class="bar '+css+'" style="width:'+100*x/max+'%"></div></div>';
  return '<div><h3>'+title+'</h3><span>Fixed · '+fixed(a)+'</span>'+bar(a,'')+'<span>Sliding · '+fixed(b)+'</span>'+bar(b,'alt')+'<b>'+(b>a?'+':'')+fixed(100*(b/a-1))+'%</b></div>';
 }).join('');
 $('plot').innerHTML='<h3>'+esc(r.name)+' · '+r.key+'</h3>'+warning(r)+(r.group==='uncovered'?'<p>No rear interface is present. Both runs use bare contact.</p>':'<div class="chart">'+graph+'</div><small>Median travel used · '+fixed(r.travel_mm)+' of 12 mm. Each chart starts at zero and has its own scale. Percentages compare the two medians.</small>');
}
$('pick').value='A29';$('pick').onchange=plot;
const tests=metric=>metric==='linear'?db.lab.filter(r=>r.site==='rear').map(r=>({model:r.build,observed:r.fast_g,prediction:r.plateau_g,error_pct:100*(r.plateau_g/r.fast_g-1)})):db.checks.filter(r=>r.metric===metric&&r.site==='rear');
$('checksums').innerHTML=[['linear','Linear acceleration'],['acceleration','Angular acceleration'],['speed','Angular speed']].map(([k,title])=>{
 const a=tests(k);return '<div><b>'+a.filter(r=>Math.abs(r.error_pct)<=5).length+'/'+a.length+'</b>'+title+' within ±5%</div>';
}).join('');
function errors(){
 const items=tests($('metric').value);
 $('errorplot').innerHTML=table(['Build','Measured','Predicted','Error'],items.map(r=>[esc(r.model),fixed(r.observed),fixed(r.prediction),'<b class="'+(Math.abs(r.error_pct)<=5?'pass':'miss')+'">'+(r.error_pct>0?'+':'')+fixed(r.error_pct)+'%</b>']))+
 '<p>' + ($('metric').value==='linear'?'The same compression law missed more often at other sites.':$('metric').value==='fixed-angle'?'Assumes angular acceleration scales with incident speed squared for a fixed angular excursion.':'Assumes the peak increases in proportion to incident speed.')+'</p>';
}
$('metric').onchange=errors;render();plot();errors();
