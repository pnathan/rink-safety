"""Build one portable page using only the Python standard library."""
import csv,json,math,sys,ast
from pathlib import Path
from collections import Counter
root=Path(__file__).resolve().parent
src=Path(sys.argv[1]) if len(sys.argv)>1 else root.parent/'restored'
site=root.parent/'_site'
site.mkdir(exist_ok=True)
def load(f):return json.loads((root/f).read_text())
def table(f):
 with (root/f).open() as file:return list(csv.DictReader(file))
def summary(s):
 return [[v[3],v[4],*v[5:7],*v[8:10]] for v in s]
d=[]
old=json.loads((src/'rank/results.json').read_text())
assert len(old)==241
corrected=load("../review/corrected.json")
for i,r in enumerate(old):
 for scenario,q in zip(r[4],corrected[str(i)],strict=True):scenario[3:5]=q
nsw={v['url']:v for v in json.loads((src/'rank/catalog.json').read_text())}
checks={v['source']:v for v in table('holdout.csv')}
for i,(n,c,t,u,y) in enumerate(old):
 if i<60:
    sport={'Bike':'Cycling','Snow':'Snow sports','Hockey':'Ice hockey','Skate':'Skate & scooter','E-bike':'Cycling','Speed skate':'Speed skating','Trail':'Mountain biking','Downhill':'BMX & downhill','Concept':'Concepts','Airbag':'Air cushions','Pre-inflated':'Cycling','Bike + snow':'Bike & snow'}[t.split(' ·')[0]]
 elif i<72:sport='Cycling'
 elif i<87:sport='Equestrian'
 elif i<91:sport='Motorsport' if i==88 else 'Motorcycling'
 elif i<96:sport='Ice hockey'
 else:
    rec=nsw[u]
    sport='Skate & scooter' if c=='NSW skate' else 'Mountain biking' if 'Mountain' in rec['typ'] else 'Cycling'
    t=f"NSW {rec['year']} · {rec['typ']} · {rec['mass']} g · {rec['shell']} · rotation feature: {rec['aim']}. Helmet STAR {rec['score']}/100. Standard impact {rec['pts'][9]}/12."
 if i in (25,26,27):t+=' Two g values, then two rad/s² values at 4.8 and 6.2 m/s.'
 if i in (28,29,30):t+=' Peak g at 3.8 and 6.2 m/s.'
 if i in (56,57,58,59):t+=' Units in order: g, rad/s and rad/s².'
 if i<=24:t+=' Peak g.'
 if i==44:t+=' Historical test in g. Activation failures reported. Only an already inflated bag is represented.'
 if i==45:t+=' Already inflated. 120 mm at 64–80 kPa. No deployment model.'
 if i==32:t+=' The RE-AKT 200 has no product-specific fit in this model.'
 if i in (46,47,48,53,54,55):t+=' Entirely hypothetical.'
 d.append(dict(n=n,s=sport,c=c,t=t,u=u,v=summary(y),a=checks.get(u)))
for r in nsw.values():
 if r['age']=='Child':
    d.append(dict(n=r['name'],s='Youth archive',c='Inventory only',t=f"NSW {r['year']} · {r['typ']} · {r['mass']} g · {r['shell']}. Child test protocol. Excluded from adult simulations.",u=r['url']))
priors=ast.literal_eval(next(x.value for x in ast.parse((root/'sim.py').read_text()).body if isinstance(x,ast.Assign) and getattr(x.targets[0],'id','')=='family'))
data=load('new.json')
for r,b,orig in zip(data,load('step.json'),load('catalog.json'),strict=True):
 assert all(r[k]==b[k]==v for k,v in orig.items())
 cat='Inventory only' if 'sim' not in r else 'Rear bands' if 'rear'in r else 'Mass proxy' if r['mass'] else 'Family proxy'
 t=r['note']
 v=None
 if 'sim' in r:
    a1,a2,h1,h2,e1,e2,k1,k2=priors[r['family']]
    mass=f"{r['mass']} g listed" if r['mass'] else f'{a1}–{a2} g assumed'
    t+=f" Model group {r['batch']+1} · {mass} · {h1}–{h2} mm liner · {e1}–{e2} MPa effective stress · {k1}–{k2} recovery · "+('low friction' if r['slip'] else 'standard friction')+'. Shared proxy. Named technologies are not reproduced.'
    v=[z[:2]+z[4:] for z in r['sim']]
 d.append(dict(n=r['name'],s=r['sport'],c=cat,t=t,u=r['source'],u2=r['independent'],v=v,bench=r.get('check'),alt=[z[0][1] for z in b['sim']] if v else None,group=r.get('batch')))
for i,r in enumerate(d):
 r['id']=i
 for k in ('u','u2'):
    assert not r.get(k) or r[k].startswith('https://'),r
 if not r.get('v'):continue
 assert len(r['v'])==4
 for v in r['v']:
    assert len(v)==6 and all(len(t)==3 and sorted(t)==t and t[0]>=0 for t in v[:2])
    assert all(0<=a<=100 for a in v[2:])
assert len(checks)==145 and len(nsw)==168
assert all(len(r['bench'])==3 for r in d if r.get('bench'))
assert sum(bool(r.get('v')) for r in d)==306
assert len(d)==337
checks_v=load('validation.json')
for label,stats in checks_v.items():
 rows=[r for r in checks.values() if label=='All' or r['type']==label]
 assert len(rows)==stats[0]
 assert abs(stats[4]-sum(abs(float(r['angular_pts_of_32'])-float(r['predicted_median'])) for r in rows)/len(rows))<.001
vt=load('virginia.json')
ref=load('reference.json')
for sport,count in dict(hockey=78,whitewater=47,bicycle=323,equestrian=58,snowsport=60).items()|{('varsity-football',40)}:
 records=vt[sport]
 assert len(records)==count==len(ref['map'][sport])
 assert [r[3] for r in records]==list(range(1,count+1))
 assert len(set(r[0] for r in records))==count
 assert all(0<=r[1]<=5 and r[2]>=0 for r in records)
 assert all(r[2]<=s[2] and r[1]>=s[1] for r,s in zip(records,records[1:]))
assert len(ref['batches'])==28
assert sum(i is not None for group in ref['map'].values() for i in group)==604
assert len(table('crosscheck.csv'))==29
payload=dict(vt=vt,ref=ref,match=table('crosscheck.csv'),rho=load('correlations.json'),rows=d,validation=checks_v,snow=table('../research/transfer.csv'))
page=(root/'index.html').read_text().replace('/*DATA*/',json.dumps(payload,allow_nan=False,ensure_ascii=False,separators=(',',':')).replace('</','<\\/')).replace('/*SCRIPT*/',(root/'app.js').read_text())
assert 'mean_proxy_pct' not in page and '/*DATA*/' not in page
(site/'archive.html').write_text(page)
print(len(d),'entries',len(set(r['s'] for r in d)),'groups',Counter(r['c'] for r in d))
import runpy
runpy.run_path(str(root.parent/'review/build.py'))
(site/'review.html').write_bytes((root.parent/'review/Review.html').read_bytes())
runpy.run_path(str(root.parent/'bare/build.py'))
(site/'bare.html').write_bytes((root.parent/'bare/Bare-head.html').read_bytes())
runpy.run_path(str(root.parent/'surfaces/build.py'))
(site/'surfaces.html').write_bytes((root.parent/'surfaces/Surfaces.html').read_bytes())
runpy.run_path(str(root.parent/'fall/build.py'))
(site/'fall.html').write_bytes((root.parent/'fall/Fall.html').read_bytes())
# Serve the frozen C++ study and its equation reference without running a second solver.
for filename in ('Human.html','Model.html'):
    (site/filename).write_bytes((root.parent/'human'/filename).read_bytes())
for filename in ('Cervical.html','Cervical-model.html','Comparison.html','Screen.html','handoff.html'):
    (site/filename).write_bytes((root.parent/'cervical'/filename).read_bytes())

# The current interface embeds C++ results. Leave the legacy atlas available.
import subprocess
subprocess.run(['node', str(root/'site.mjs')],check=True)
