function comparison(s){
 const a=s.q;
 const line=(label,q,mx,col)=>'<div class=row><span>'+label+'</span><b>'+q.map(x=>+x.toFixed(1)).join(' · ')+'</b></div><div class=axis style="margin-bottom:16px"><i style="background:'+col+';left:'+100*q[0]/mx+'%;width:'+100*(q[2]-q[0])/mx+'%"></i><b style="left:'+100*q[1]/mx+'%"></b></div>';
 const interval=(j,u,v)=>{
  const q=a[j],mx=Math.max(q[2],u[2],v[2])*1.05;
  return '<h3>'+titles[j]+' ('+units[j]+')</h3>'+line('Rink simulation',q,mx,'#15866c')+line('Concussion reported',u,mx,'#bd6c38')+line('Other crashes',v,mx,'#748ca9')+
  '<p>Simulated median is <b>'+(q[1]/u[1]).toFixed(2)+'×</b> the concussion group mean. The displayed bands '+(q[0]>u[2]?'are separate, with the model above the reference.':q[2]<u[0]?'are separate, with the model below the reference.':'overlap.')+'</p>';
 };
 let pivot=idx('sc')===2,v=pivot?6.59748:5.82032;
 return '<details open><summary>Where does this sit relative to reported concussions?</summary>'+
 '<p class=muted>Each chart starts at zero. The green range is the simulated 5th–95th percentile. The other two show published means and reported ± spreads in 23 reconstructed bicycle crashes. They use different statistics.</p>'+
 interval(0,[76.9,111.4,145.9],[63.1,107.1,151.1])+interval(2,[11.5,18.5,25.5],[5,15,25])+
 '<p><a href="https://pmc.ncbi.nlm.nih.gov/articles/PMC8452122/">Five cases reported or suggested concussion</a>, with only two reported hospital diagnoses. The other 18 had incomplete outcome data. The two groups overlap substantially. The study reports resultant rotation, while this model has pitch only.</p>'+
 '<p>For additional context, the mean concussive rotational acceleration in <a href="https://pubmed.ncbi.nlm.nih.gov/22012081/">collegiate football</a> was 5,022 rad/s². This value falls '+(a[1][0]>5022?'below':a[1][2]<5022?'above':'inside')+' the modeled pitch interval. This comparison across sports cannot provide a probability of injury or a safety factor.</p></details>'+
 '<details><summary>Force, impulse and ideal stopping distance</summary>'+
 [[6,'Peak deck reaction','kN'],[9,'Peak net head load, filtered','kN'],[10,'Normal deck impulse','N·s'],[8,'Time above 100 N','ms']].map(([k,t,u])=>'<p>'+t+' <b>'+a[k][1].toFixed(1)+' '+u+'</b> ('+a[k][0].toFixed(1)+'–'+a[k][2].toFixed(1)+')</p>').join('')+
 '<p>Head load is filtered resultant specific acceleration times head mass. The unfiltered deck reaction includes forces on the helmet. Neither equals force on brain tissue.</p><p>At '+v.toFixed(2)+' m/s a 4.45 kg head alone carries '+(4.45*v*v/2).toFixed(1)+' J of normal kinetic energy. Even ideal constant net deceleration at the bicycle study mean of 111.4 g would require '+(1000*v*v/(2*9.80665*111.4)).toFixed(1)+' mm of travel, using d = v²/(2a). Real pulses peak above their average. This illustrative distance is neither a safe liner thickness nor a concussion threshold.</p></details>'
}
function screen(){
 const pool=rows.filter(r=>!r.flag&&r.stars>=4);
 const e=$('screen');
 if(idx('age')||!pool.length){e.innerHTML='';return}
 const best=pool.reduce((a,b)=>a.pts[3]>b.pts[3]?a:b);
 const q=sim(best).q;
 const metric=idx('metric');
 const lowest=pool.reduce((a,b)=>sim(a).q[metric][1]<sim(b).q[metric][1]?a:b);
 const l=sim(lowest).q[metric],n=pool.filter(r=>sim(r).q[metric][0]<=l[2]&&sim(r).q[metric][2]>=l[0]).length;
 e.innerHTML='<details open><summary>Candidate screen · '+pool.length+' in current selection</summary><p>Exploratory filter: at least four NSW stars with no published modifier. This is a comparison choice, not a certification rule. Check local certification, actual fit, rear coverage and retention separately.</p>'+
 '<p>Highest observed angular score in this group: <b>'+Math.max(...pool.map(r=>r.pts[3]))+'/32</b> — '+pool.filter(r=>r.pts[3]===best.pts[3]).map(r=>esc(r.name)).join(', ')+'.</p>'+
 '<p>Lowest simulated median for '+titles[metric].toLowerCase()+': <b>'+esc(lowest.name)+'</b>, '+fmt(l[1],metric)+' '+units[metric]+'. '+n+' of '+pool.length+' intervals intersect that model’s interval, including its own. This describes uncertainty in a single measure. It does not establish superiority.</p></details>';
}
