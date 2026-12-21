import fs from 'node:fs';
import assert from 'node:assert/strict';
import {fileURLToPath} from 'node:url';
process.chdir(fileURLToPath(new URL('.',import.meta.url)));
const read=name=>fs.readFileSync(name,'utf8'), dir='../cervical/';
const csv=name=>{
 const [cols,...rows]=read(dir+name+'.csv').trim().split(/\r?\n/).map(s=>s.split(','));
 return rows.map(r=>{
  assert.equal(r.length,cols.length);
  return Object.fromEntries(cols.map((k,i)=>[k,r[i]!==''&&Number.isFinite(+r[i])?+r[i]:r[i]]));
 });
};
const byKey=x=>new Map(x.map(r=>[r.key,r]));
const current=byKey(csv('rotation-summary')),previous=byKey(csv('comparison'));
const extra=new Map(read(dir+'supplement.tsv').trim().split('\n').map(r=>r.split('\t')).map(([id,type,m,h])=>[id,{mass:+m,h:+h,origin:type==='youth'&&id!=='A302'?'listed':'assumed'}]));
const list=JSON.parse(read(dir+'inventory.json')).map(r=>{
 const q=current.get(r.key),b=previous.get(r.key);
 assert(q&&q.omega>0&&q.twist_g>0&&q.straight_g>0);
 assert(r.kind<0?extra.has(r.key):!!b);
 if(b)assert(Math.abs(q.g-b.g_median)<.05);
 const {name,sport,key,evidence,url,mass,h,origin}=r;
 return {name,sport,key,evidence,url,mass,h,origin,...extra.get(key),...q,profile:b?.profile,drop:b?.drop_mid,second:b?.two_speed_drop_g};
});
assert.equal(list.length,943);
const data={list,checks:csv('angular-check'),lab:csv('bench-audit')};
const inline=JSON.stringify(data).replaceAll('</','<\\/');
const html=read('site.html').replace('/*STYLE*/',()=>read('site.css')).replace('/*DATA*/',()=>inline).replace('/*APP*/',()=>read('site.js'));
fs.mkdirSync('../_site',{recursive:true});
fs.writeFileSync('../_site/index.html',html);
for(const name of ['rotation-summary','records','bench-audit','angular-check','rotation-fixed','rotation-slip','comparison'])
 fs.copyFileSync(dir+name+'.csv','../_site/'+name+'.csv');
