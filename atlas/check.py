"""Score predictions saved BEFORE fitting the NSW angular observations."""
from pathlib import Path
import numpy as np, json,csv,sys
from scipy.stats import spearmanr,rankdata
root=Path(__file__).resolve().parent
src=Path(sys.argv[1]) if len(sys.argv)>1 else root.parent/'restored'/'nsw'
D=[json.loads(f.read_text()) for f in sorted((src/'runs').glob('*.json'))]
D=[d for d in D if d['age']=='Adult']
assert len(D)==145
with open(root/'holdout.csv','w') as file:
 w=csv.writer(file);w.writerow(['name','type','angular_pts_of_32','q05','predicted_median','q95','source'])
 for d in D:w.writerow([d['name'],d['typ'],d['pts'][3],*d['angularBefore'],d['url']])
def calc(d):
 a=np.array([r['pts'][3] for r in d])
 l,b,h=np.array([r['angularBefore'] for r in d]).T
 null=[np.median(np.delete(a,i)) for i in range(len(a))]
 ix=np.random.default_rng(709).integers(0,len(d),(3000,len(d)))
 def scale(v):
    u=rankdata(v,axis=1);u-=u.mean(1,keepdims=True);den=np.linalg.norm(u,axis=1,keepdims=True);return u/np.where(den>0,den,np.nan)
 if np.ptp(a)==0 or np.ptp(b)==0:return [len(a),None,None,None,*np.round([np.mean(abs(b-a)),np.mean(abs(null-a)),np.mean((a>=l)&(a<=h))],3)]
 ci=np.nanpercentile((scale(a[ix])*scale(b[ix])).sum(1),[2.5,97.5])
 return [len(a),*np.round([spearmanr(a,b).statistic,*ci,np.mean(abs(b-a)),np.mean(abs(null-a)),np.mean((a>=l)&(a<=h))],3)]
out={s:calc([d for d in D if d['typ']==s or s=='All']) for s in ['All']+sorted(set(r['typ'] for r in D))}
print(out)
(root/'validation.json').write_text(json.dumps(out))
