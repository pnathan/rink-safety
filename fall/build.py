from pathlib import Path
import csv,statistics as st,math
root=Path(__file__).resolve().parent
def read(f):
 with (root/(f+'.csv')).open() as z:return [{k:(v if k=='first' else float(v) if v else None) for k,v in r.items()} for r in csv.DictReader(z)]
D,C,V=map(read,['main','checks','variants'])
assert (len(D),len(C),len(V))==(768,296,288)
assert all(r['hit'] and r['first']=='pelvis' for r in D)
def rows(s,t,n=0,d=D):return [r for r in d if r['surface']==s and r['twist']==t and r['active']==n]
def values(d,k):return [r[k] for r in d if r[k]!=None]
def mid(d,k):return st.median(values(d,k))
for r in C:
 ref=rows(r['surface'],abs(r['twist']),r['active'])[int(r['draw'])]
 for k in ('down_ms','alpha','lag','g'):
  delta=abs(r[k]/ref[k]-1)
  if r['twist']==-1:assert delta<1e-4
  if r['us']==10:assert delta<.02
def band(d,k):
 x=sorted(values(d,k));p=0 if k in ('g','alpha') else 2
 def q(fr):
  i=(len(x)-1)*fr;j=int(i)
  return x[j]+(i-j)*(x[j+1]-x[j])
 return f'{st.median(x):,.{p}f}<small>{q(.05):,.{p}f}–{q(.95):,.{p}f}</small>'
def table(n):
 t='<div><table><tr><th>Surface / motion<th>Down m/s<th>Head g<th>Angular rad/s²<th>Δω₁₀ rad/s<th>Lag °<th>Before hit °<th>Coronal °<th>Axial °<th>Force kN'
 for s,name in enumerate(['Concrete','Hardwood','2 in mat']):
  for i in range(2):
   d=rows(s,i,n);assert len(d)==64
   t+=f'<tr><td>{name} · {["straight","twist"][i]}'+''.join('<td>'+band(d,k) for k in 'down_ms g alpha dw10 lag lag_pre coronal axial force_kN'.split())
 return t+'</table></div>'
def plot():
 s='<svg viewBox="0 0 620 265" role="img" aria-label="Two example rotational responses aligned on first head contact">'
 for y in [0,5,10,15,20]:
  h=215-9*y
  s+=f'<path d="M45 {h}h550" stroke="#cedada"/><text x="7" y="{h+4}">{y}°</text>'
 for t in [-60,-40,-20,0,20,40,60]:
  x=320+t*4.5
  s+=f'<text x="{x}" y="238" text-anchor="middle">{t}</text>'
 s+='<path d="M320 28V215" stroke="#263c43" stroke-dasharray="5 3"/><text x="320" y="18" text-anchor="middle">Head contact</text><text x="320" y="261" text-anchor="middle">Time (ms)</text>'
 for k,col in enumerate(['#00726c','#bf4a16']):
  points=[]
  for r in read('history'+str(k)+'0'):
   t=r['relative_ms']
   if abs(t)<=60:points.append('%.2f,%.2f'%(320+t*4.5,215-9*math.sqrt(sum(r['theta_'+a]**2 for a in 'xyz'))))
  s+=f'<polyline stroke="{col}" stroke-width="2.8" fill="none" points="{" ".join(points)}"/>'
 return s+'</svg>'
v='<div><table><tr><th>Hardwood assumption<th>Straight lag<th>Twist lag<th>Straight speed<th>Twist speed'
for i,name in enumerate(['Reference shoulder, 97 mm','Compliant neck, 97 mm','Smaller shoulder, 77 mm','Larger shoulder, 117 mm']):
 d=[r for r in (V if i else D) if r.get('variant',0)==i and r['draw']%4==0]
 v+='<tr><td>'+name+''.join(f'<td>{mid(rows(1,t,0,d),k):.2f} {u}' for k,u in [('lag','°'),('down_ms','m/s')] for t in (0,1))
v+='</table></div>'
page=(root/'template.html').read_text().replace('MAIN_TABLE',table(0)).replace('ACTIVE_TABLE',table(1)).replace('CHART',plot()).replace('VARIANTS',v)
(root/'Fall.html').write_text(page)
