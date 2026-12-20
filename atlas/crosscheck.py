"""Descriptive associations only. Each dataset uses a different impact distribution."""
from pathlib import Path
import csv,json,sys,re
import numpy as np
from scipy.stats import spearmanr
root=Path(__file__).resolve().parent
src=Path(sys.argv[1]) if len(sys.argv)>1 else root.parent/'restored'
def norm(s):return re.sub('[^a-z0-9]','',s.lower())
V=json.loads((root/'virginia.json').read_text())['bicycle']
lookup={norm(r[0]):r for r in V}
assert len(lookup)==len(V)
nsw={r['url']:r for r in json.loads((root.parent/'rank/catalog.json').read_text()) if r['age']=='Adult'}
data=json.loads((src/'rank/results.json').read_text())
p=[]
for name,cat,t,url,res in data:
 if url not in nsw or norm(name) not in lookup:continue
 v=lookup[norm(name)]
 p.append([name,v[0],url,nsw[url]['score'],v[2],*[s[j][1] for s in res[::2] for j in [3,4]]])
with (root/'crosscheck.csv').open('w') as f:
 w=csv.writer(f);w.writerow('nsw_name vt_name source NSW_points VT_STAR drop_g drop_pitch pivot_g pivot_pitch'.split());w.writerows(p)
x=np.array([a[3:] for a in p])
x[:,0]*=-1 # Orient both laboratory results so lower is better
i=np.random.default_rng(886).integers(0,len(x),(3000,len(x)))
from scipy.stats import rankdata
z=rankdata(x[i],axis=1);z-=z.mean(1,keepdims=True);z/=np.linalg.norm(z,axis=1,keepdims=True)
stats=[]
for j in [0,2,3,4,5]:
 ci=np.percentile((z[:,:,1]*z[:,:,j]).sum(1),[2.5,97.5])
 stats.append([round(float(y),3) for y in [spearmanr(x[:,1],x[:,j]).statistic,*ci]])
print(len(p),stats)
(root/'correlations.json').write_text(json.dumps(stats))
