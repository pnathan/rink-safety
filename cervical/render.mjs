import fs from 'node:fs';
import assert from 'node:assert/strict';
const read=f=>fs.readFileSync(f,'utf8');
const rows=JSON.parse(read('inventory.json'));
const results=read('comparison.csv');
const keys=new Set(results.trim().split('\n').slice(1).map(l=>l.split(',')[0]));
assert.equal(keys.size,910);
for(const r of rows)assert.equal(keys.has(r.key),r.kind>=0);
const safe=x=>JSON.stringify(x).replaceAll('</','<\\/');
fs.writeFileSync('Screen.html',read('screen-template.html')
 .replace('/*INVENTORY*/',()=>safe(rows)).replace('/*SUMMARY*/',()=>safe(results)));
