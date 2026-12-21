// Export the built atlas without recomputing any legacy scores.
import fs from 'node:fs';
import assert from 'node:assert/strict';
const read=p=>fs.readFileSync(p,'utf8');
const db=JSON.parse(read('../_site/index.html').split('const DB=')[1].split(';\n')[0]);
const extra=JSON.parse(read('../atlas/new.json'));
const rows=[];
const midpoint=f=>{const [a,b]=db.ref.families[f];return (a+b)/2};
function add(key,name,sport,evidence,url,mass,origin,h,anchor,kind=0){
  if(anchor)assert(mass>0 && h>0 && anchor[0]>0 && anchor[2]>=anchor[1]);
  rows.push({key,name,sport,evidence,url,mass,origin,h,anchor,kind});
}
for(const {id,n,s,c,t,u,v} of db.rows){
  let mass=0, origin='assumed', h=25;
  if(v){
    if(id>=264){
      const r=extra[id-264];assert.equal(n,r.name);
      const f=db.ref.families[r.family];
      mass=r.mass||midpoint(r.family); h=(f[2]+f[3])/2;
      if(r.mass)origin='listed';
    }else{
      mass=Number(t.match(/Nominal mass ([\d.]+) g/)?.[1]||t.match(/NSW .*?· ([\d.]+) g/)?.[1]);
      if(mass)origin='listed';
      else mass=({'Ice hockey':560,'Snow sports':510,'Skate & scooter':470,Equestrian:525,Motorcycling:1500,Motorsport:1500,'Air cushions':315})[s]||320;
      if(s==='Ice hockey')h=22;
      if(s==='Equestrian')h=28;
      if(id>=87&&id<=90)h=39;
      if(id>=44&&id<=48)h=[115,120,100,55,25][id-44];
      if(id>=53&&id<=55)h=[40,60,80][id-53];
      if(id===56)h=42;
    }
  }
  add('A'+id,n,s,c,u,mass,origin,h,v?.[0][0],!v?-1:id>=28&&id<=30?id-27:id>=87&&id<=90?id-83:0);
}
for(const [sport,list] of Object.entries(db.vt)){
  list.forEach(([name],i)=>{
    const j=db.ref.map[sport][i],b=db.ref.batches[j], [f,m]=b?.signature||[];
    const r=db.ref.families[f];
    add('V'+rows.length,name,sport,b?'Shared VT family '+j:'Inventory only',
      'https://www.helmet.beam.vt.edu/'+sport+'-helmet-ratings.html',
      b?m||midpoint(f):0,m?'listed':'assumed',b?(r[2]+r[3])/2:0,b?.sim[0][0],b?0:-1);
  });
}
assert.equal(rows.length,943);
assert.equal(rows.filter(x=>x.anchor).length,910);
fs.writeFileSync('inventory.json',JSON.stringify(rows));
fs.writeFileSync('screen.tsv',rows.filter(x=>x.anchor).map(x=>[x.key,x.kind,x.mass,x.h,...x.anchor].join('\t')).join('\n')+'\n');
