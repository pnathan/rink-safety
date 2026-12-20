const $=id=>document.getElementById(id),esc=x=>String(x).replaceAll('&','&amp;').replaceAll('<','&lt;').replaceAll('>','&gt;').replaceAll('"','&quot;')
const rows=DB.rows, unique=k=>[...new Set(rows.map(r=>r[k]))].sort(), pins=new Set()
const table=(headers,vals)=>'<table><thead><tr>'+headers.map(x=>'<th>'+esc(x)+'</th>').join('')+'</tr></thead><tbody>'+vals.map(row=>'<tr>'+row.map(x=>'<td>'+esc(x)+'</td>').join('')+'</tr>').join('')+'</tbody></table>'
const add=(id,k)=>unique(k).forEach(n=>$(id).add(new Option(n,n)))
add('sport','s');add('evidence','c')
let pg=0,filtered=[],state='skate'
const step=12,idx=()=>2*$('fall').selectedIndex+$('deck').selectedIndex,measure=()=>$('metric').selectedIndex
const rnd=Math.round, pct=x=>x.toFixed(1)+'%',range=v=>rnd(v[0])+'–'+rnd(v[2]),units=()=>measure()?'rad/s²':'g'
const norm=s=>s.toLowerCase().replaceAll('eight','8').normalize('NFD').replace(/[\u0300-\u036f]/g,'').replace(/[^a-z0-9]/g,'')
const alias={'Cycling':'bicycle biking kick scooter recreational roller skating inline','Motorcycling':'atv utv power boating motorized bicycle powered scooter','Whitewater':'canoeing kayaking rafting paddling','Snow sports':'ski snowboard snow tubing ice skating sledding','Skate & scooter':'skateboard roller derby longboard aggressive trick inline skating','Equestrian':'horseback riding','Climbing & caving':'rock wall climbing spelunking mountaineering','Motocross':'dirt minibike'}
const inView=r=>(state==='pins'?pins.has(r.id):state==='rear'?r.c.startsWith('Rear'):state==='skate'?r.c==='NSW skate':true)&&(!$('sport').value||r.s===$('sport').value)&&(!$('evidence').value||r.c===$('evidence').value)&&[r.n,r.s,r.c,alias[r.s]||''].some(t=>norm(t).includes(norm($('search').value)))
function info(r){
 let v=r.v?.[idx()],s='<p>'+esc(r.t)+'</p>'
 if(r.u)s+='<a rel="noopener" target="_blank" href="'+esc(r.u)+'">Source ↗</a> '
 if(r.u2)s+=' · <a rel="noopener" target="_blank" href="'+esc(r.u2)+'">Lab or product record ↗</a>'
 if(r.a){let a=r.a;s+='<p><b>NSW oblique score</b> · measured '+a.angular_pts_of_32+'/32 · before angular fitting '+a.predicted_median+' ('+a.q05+'–'+a.q95+'). Higher points are better in this lab test.</p>'}
 if(!v)return s+'<p class="only">Excluded from the adult simulation.</p>'
 s+='<div class="scroll">'+table(['Case','Linear g','Pitch rad/s²'],r.v.map((x,i)=>[['Drop · stiff','Drop · resilient','Pivot · stiff','Pivot · resilient'][i],...x.slice(0,2).map(z=>rnd(z[1])+' ('+range(z)+')')]))+'</div>'
 if(r.alt)s+='<p>Inner mass sensitivity · prior step rule '+rnd(r.alt[idx()])+' g · continuous cap '+rnd(v[0][1])+' g. These are unvalidated model variants.</p>'
 if(r.bench?.length)s+='<p>Rigid-anvil compatibility with a 275 g ceiling. The last column counts valid draws under the ceiling.</p>'+table(['Speed','Median','Within band'],r.bench.map(([valid,n,y],i)=>[[6,7.5,8.5][i]+' m/s',y+' g',n+' / '+valid]))
 return s+'<p>Selected case · excluded '+pct(v[2])+' · stop '+pct(v[3])+' · large angle '+pct(v[4])+' · late load '+pct(v[5])+'</p><button data-id="'+r.id+'">'+(pins.has(r.id)?'Unpin':'Pin for comparison')+'</button>'
}
function render(){
 const j=idx(),m=measure(),val=r=>r.v?.[j][m],order=$('sort').selectedIndex
 filtered=rows.filter(inView).sort((a,b)=>{if(order){if(!a.v||!b.v)return Number(!!b.v)-Number(!!a.v);let d=val(a)[1]-val(b)[1];if(d)return order===1?d:-d}return a.n.localeCompare(b.n)})
 const mx=Math.ceil(Math.max(1,...filtered.map(r=>val(r)?.[2]||0))/(m?1000:50))*(m?1000:50)
 let end=Math.max(1,Math.ceil(filtered.length/step));pg=Math.max(0,Math.min(end-1,pg))
 $('count').textContent=filtered.length+' entries · '+filtered.filter(r=>r.v).length+' simulated · axis 0–'+mx+' '+units()+' · dot = median, line = 5th–95th percentiles across draws.'
 $('context').textContent=state==='skate'?'Skate and scooter check: only 4 of 21 measured angular scores fell inside the predicted ranges. The bars below describe simulated motion, not injury risk.':state==='pins'?'Pinned entries share the selected fall and floor. Their laboratory methods and prior assumptions may differ.':'Models with the same assumed construction can give identical results. Sorting orders one modeled quantity, not protection against injury.'
 for(let k of ['skate','rear','reset','compare'])$(k).setAttribute('aria-pressed',String(({reset:'all',compare:'pins'})[k]===state||k===state))
 $('compare').textContent='Pinned ('+pins.size+')'
 $('rows').innerHTML=filtered.slice(pg*step,(pg+1)*step).map(r=>{
 let v=val(r)
 return '<details class="row'+(pins.has(r.id)?' chosen':'')+'"><summary><div><b>'+esc(r.n)+'</b><small>'+esc(r.s)+' · '+esc(r.c)+'</small></div>'+(v?'<div aria-hidden="true" class="bar"><i style="left:'+100*v[0]/mx+'%;width:'+100*(v[2]-v[0])/mx+'%"></i><em style="left:'+100*v[1]/mx+'%"></em></div><div class="num"><b style="display:none"></b>'+rnd(v[1])+' '+units()+'<small>'+range(v)+'</small></div>':'<div></div><span class="num only">No simulation</span>')+'</summary><div class="extra">'+info(r)+'</div></details>'
 }).join('')||'<p>No matches. Try All entries or change the search.</p>'
 $('prev').disabled=!pg;$('next').disabled=pg+1>=end;$('pg').textContent='Page '+(pg+1)+' / '+end
}
function choose(k,s=''){
 state=k;pg=0;$('sport').value=s;$('evidence').value='';$('search').value='';render()
}
for(let [id,key] of Object.entries({reset:'all',skate:'skate',rear:'rear',compare:'pins'}))$(id).onclick=()=>choose(key)
for(let id of ['sport','evidence','search','metric','sort','deck','fall'])$(id).oninput=()=>{if(['sport','evidence','search'].includes(id))state='all';pg=0;render()}
for(let id of ['prev','next'])$(id).onclick=()=>{pg+=id==='prev'?-1:1;render();$('count').scrollIntoView()}
$('rows').onclick=e=>{if(e.target.dataset.id==null)return;let id=+e.target.dataset.id;if(pins.has(id))pins.delete(id);else pins.add(id);render()}
for(let s of unique('s')){let b=document.createElement('button');b.textContent=s+' · '+rows.filter(r=>r.s===s).length;b.onclick=()=>{choose('all',s);$('explore').scrollIntoView()};$('groups').append(b)}
function save(name,cells){
 const csv=cells.map(row=>row.map(x=>'"'+String(x??'').replaceAll('"','""')+'"').join(',')).join('\r\n')
 const a=document.createElement('a');a.href=URL.createObjectURL(new Blob([csv],{type:'text/csv;charset=utf-8'}));a.download=name+'.csv';a.click();setTimeout(()=>URL.revokeObjectURL(a.href),5000)
}
$('csv').onclick=()=>save('rink-cases',[['name','sport','evidence','notes','source','additional_source','case','g05','g50','g95','pitch05','pitch50','pitch95','excluded_pct','stop_pct','large_angle_pct','late_load_pct'],...filtered.flatMap(r=>(r.v||[null]).map((v,i)=>[r.n,r.s,r.c,r.t,r.u,r.u2,...(v?[['drop_stiff','drop_resilient','pivot_stiff','pivot_resilient'][i],...v.flat()]:['inventory only',...Array(10).fill('')])]))])
const pairs=rows.filter(r=>r.a).map(r=>r.a)
$('hold').onclick=()=>save('nsw-validation',[Object.keys(pairs[0]),...pairs.map(r=>Object.values(r))])
for(let k in DB.validation)$('cohort').add(new Option(k,k))
$('cohort').value='Skateboard & Scooter'
function plot(){
 let c=$('cohort').value,p=pairs.filter(r=>c==='All'||r.type===c),x=a=>42+10*a,y=a=>340-10*a
 let svg='<svg viewBox="0 0 396 388" role="img" aria-label="Measured angular points horizontally and predicted points vertically. Diagonal shows exact agreement."><g fill="#45606d" font-size="12"><text x="42" y="13">Predicted points</text><text x="261" y="381">Measured points</text>'
 for(let i=0;i<=32;i+=8)svg+='<path stroke="#d8e2e3" d="M42 '+y(i)+'H362 M'+x(i)+' 20V340"/><text x="13" y="'+(y(i)+4)+'">'+i+'</text><text x="'+(x(i)-6)+'" y="360">'+i+'</text>'
 svg+='<path stroke="#be6722" stroke-width="2" stroke-dasharray="5 4" d="M42 340L362 20"/>'
 for(let r of p)svg+='<circle cx="'+x(r.angular_pts_of_32)+'" cy="'+y(r.predicted_median)+'" r="5" fill="#06786c" opacity=".7"><title>'+esc(r.name)+' · measured '+r.angular_pts_of_32+' · predicted '+r.predicted_median+'</title></circle>'
 $('graph').innerHTML=svg+'</g></svg><p class="muted">'+p.length+' helmets · above the diagonal means the model overestimated lab performance.</p>'
}
$('cohort').oninput=plot
$('stats').innerHTML=table(['Cohort','n','ρ (95% interval)','MAE','Baseline MAE','Coverage'],Object.entries(DB.validation).map(([s,[n,r,l,h,a,b,c]])=>[s,n,r==null?'—':r+' ('+l+' to '+h+')',a,b,pct(100*c)]))
$('snow').innerHTML=table(['Model','Metric','Observed','Predicted','Error'],DB.snow.map(r=>[r.model,({rad_s2:'rad/s²',rad_s:'rad/s'})[r.metric]||'g',r.high_observed,r.median,r.error_pct+'%']))
let ms=rows.filter(r=>r.bench?.length)
$('moto').textContent='At 8.5 m/s, '+ms.filter(r=>r.bench[2][2]>275).length+' of '+ms.length+' simulated medians exceed 275 g. This systematic mismatch prevents using these rows as helmet performance estimates.'
plot();render()

const vtNames={hockey:'Ice hockey',bicycle:'Cycling',equestrian:'Equestrian',snowsport:'Snow sports',whitewater:'Whitewater','varsity-football':'Varsity football'}
for(let key in vtNames)$('vtgroup').add(new Option(vtNames[key]+' · '+DB.vt[key].length,key))
let vtPage=0,vtRows=[]
function lab(){
 const key=$('vtgroup').value,q=norm($('vtq').value)
 $('vtlink').href='https://helmet.beam.vt.edu/'+key+'-helmet-ratings.html'
 vtRows=DB.vt[key].filter(r=>norm(r[0]).includes(q))
 const pages=Math.max(1,Math.ceil(vtRows.length/8))
 vtPage=Math.min(Math.max(0,vtPage),pages-1)
 $('vtn').textContent=vtRows.length+' records · select a lab row to see a shared simulation and its input assumptions.'
 $('vtrows').innerHTML=vtRows.slice(vtPage*8,vtPage*8+8).map(([name,stars,score,rank,lbs])=>{
   let id=DB.ref.map[key][rank-1],r=DB.ref.batches[id],body='No compatible shell model.'
   if(r){
      let [k,m,slip]=r.signature,[lo,hi,a,b,c,d]=DB.ref.families[k]
      body='<b>Reference group '+(id+1)+' · shared assumptions only</b><p>This is a family sensitivity test. It is not an individual prediction for '+esc(name)+'. '+(lbs?lbs+' lb listed with facemask ('+m+' g)':lo+'–'+hi+' g assumed')+' · '+a+'–'+b+' mm effective depth · '+c+'–'+d+' MPa · '+(slip?'slip':'standard shear')+' assumption.</p><div class="scroll">'+table(['Case','Linear g','Pitch rad/s²','Stop share'],r.sim.map((v,j)=>[['Drop · stiff','Drop · resilient','Pivot · stiff','Pivot · resilient'][j],...v.slice(0,2).map(x=>rnd(x[1])+' ('+range(x)+')'),pct(v[5])]))+'</div>'
   }
   return '<details class="row"><summary><b>'+esc(name)+'</b><span>Rank '+rank+' · '+stars+' / 5 stars</span><span class="num">STAR '+score.toFixed(2)+'</span></summary><div class="extra">'+body+'</div></details>'
 }).join('')||'No matching record in this series.'
 $('vtpage').textContent='Page '+(vtPage+1)+' / '+pages;$('vtprev').disabled=!vtPage;$('vtnext').disabled=vtPage===pages-1
}
$('vtq').oninput=()=>{vtPage=0;lab()}
$('vtgroup').oninput=()=>{$('vtq').value='';vtPage=0;lab()}
for(let k of ['vtprev','vtnext'])$(k).onclick=()=>{vtPage+=k==='vtprev'?-1:1;lab();$('vtn').scrollIntoView()}
$('vtexport').onclick=()=>{let key=$('vtgroup').value;save(key+'-ratings',[['lab_protocol','name','stars','STAR','rank','configuration_lbs','shared_group','source'],...vtRows.map(([n,s,v,r,m])=>[key,n,s,v,r,m,DB.ref.map[key][r-1]==null?'':DB.ref.map[key][r-1]+1,$('vtlink').href])])}
$('matches').onclick=()=>save('cross-lab',[Object.keys(DB.match[0]),...DB.match.map(r=>Object.values(r))])
$('cor').innerHTML=table(['Compared with VT bicycle STAR','ρ','95% interval'],DB.rho.map(([r,l,h],i)=>[['Reversed NSW total','Drop · g','Drop · pitch','Pivot · g','Pivot · pitch'][i],r,l+' to '+h]))
lab()
