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
 return {name,sport,key,evidence,url,mass,h,origin,...extra.get(key),...q,profile:b?.profile,drop:b?.drop_mid,second:b?.two_speed_drop_g};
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
function card(r){
 const link=r.url?'<a href="'+esc(r.url)+'" target="_blank" rel="noreferrer">Source record ↗</a>':'No product source';
 const pair=table(['Individual run','g','rad/s²','rad/s'],['straight','twist'].map(k=>[k==='twist'?'Twisting':'Straight',fixed(r[k+'_g']),fmt(r[k+'_alpha']),fixed(r[k+'_omega'])]));
 const action=special(r)?'<button data-view="'+r.key+'">Inspect</button>':'<button data-pin="'+r.key+'" aria-pressed="'+pin.has(r.key)+'" class="'+(pin.has(r.key)?'active':'')+'">'+(pin.has(r.key)?'Remove':'+ Compare')+'</button>';
 return '<article><div class="row"><div><small>'+esc(r.sport)+' · '+r.key+'</small><h3>'+esc(r.name)+'</h3><small class="tags">'+type(r)+'</small></div><div><small>Linear · g</small><strong>'+fmt(r.g)+'</strong></div><div><small>Angular · rad/s²</small><strong>'+fmt(r.alpha)+'</strong></div><div><small>Speed · rad/s</small><strong>'+fixed(r.omega)+'</strong></div>'+action+'</div>'+warning(r)+'<details><summary>Individual runs and assumptions</summary>'+pair+
 '<p>'+esc(r.evidence)+' · '+(r.profile!=null?'Profile '+r.profile+' · ':'')+r.mass+' g mass ('+r.origin+') · '+r.h+' mm assumed clearance.</p>'+
 (r.drop?'<p>Isolated drop · '+fmt(r.drop)+' g'+(r.second?' / '+fmt(r.second)+' g using both test speeds':'')+'</p>':'')+
 '<div class="line"><button data-view="'+r.key+'">View rotation ↓</button>'+link+'</div></details></article>';
}
let filtered=[],limit=12;
function render(){
 const term=$('query').value.toLowerCase().trim(),sport=$('sport').value,group=$('group').value,k=$('sort').value;
 filtered=db.list.filter(r=>(!term||(r.name+' '+r.key).toLowerCase().includes(term))&&(!sport||sport===r.sport)&&(!group||(group==='extra'?special(r):r.group===group)));
 if(k!=='key')filtered.sort((a,b)=>k==='name'?a.name.localeCompare(b.name):Number(special(a))-Number(special(b))||a[k]-b[k]);
 $('count').textContent=filtered.length+' records · '+filtered.filter(special).length+' hypothetical · Fixed interface medians';
 $('cards').innerHTML=filtered.slice(0,limit).map(card).join('')||'<p>No matches. Choose All 943 to clear filters.</p>';
 $('more').hidden=filtered.length<=limit;
 $('tray').hidden=!pin.size;
 $('tray').innerHTML='<div class="line"><h3>Comparison · fixed interface</h3><button id="clear">Clear</button></div>'+table(['Model','g','rad/s²','rad/s','Isolated g'],[...pin].map(id=>{const r=byKey.get(id);return [esc(r.name)+' · '+id,fmt(r.g),fmt(r.alpha),fixed(r.omega),fmt(r.drop)]}));
 for(const b of document.querySelectorAll('[data-pin]'))b.disabled=pin.size>=4&&!pin.has(b.dataset.pin);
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
 if(id){pin.has(id)?pin.delete(id):pin.add(id);render()}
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
