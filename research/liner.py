"""Retrospective ablation. Reuses archived physical trajectories, never fits oblique outputs."""
import csv,json,sys
from pathlib import Path
import numpy as np
from scipy.stats import spearmanr
root=Path(__file__).resolve().parent
src=Path(sys.argv[1]) if len(sys.argv)>1 else root.parent/'restored'/'rank'
def q(x,w):
    i=x.argsort()
    a=w[i]/sum(w)
    return np.interp([.05,.5,.95],a.cumsum()-a/2,x[i])
def good(y):
    return (y[:,3:6]<1).all(1)&np.isfinite(y).all(1)
def liner(name):
    if 'MIPS' in name.upper() or name.startswith('Back on Track') or name=='Tec Nice':return 'slip'
    if any(s in name for s in ['6D ','WaveCel','SPIN']):return 'mixed'
    return 'standard'
with open(root/'liner.csv','w') as f:
 w=csv.writer(f)
 w.writerow(['sport','name','prior','metric','measured','mixed_median','matched_q05','matched_median','matched_q95'])
 for h in (0,1):
    data=np.load(src/f'{h}.npz')
    x=data['x']; slip=data['u'][:,12]<.5
    rows=[]
    for sport,name,g,b in json.loads((src/'lab.json').read_text()):
        if sport!=h:continue
        group=liner(name)
        mask={'slip':slip,'standard':~slip,'mixed':np.ones(len(slip),bool)}[group]
        weights=sum(np.exp(-.5*((x[:,k,0]-np.mean(g))/18)**2)*good(x[:,k]) for k in ([0] if h else [0,1]))
        weights*=good(x[:,2])
        line=[]
        for j,label in enumerate(['g','krad_s2','rad_s']):
            v=x[:,2,j]/(1000 if j==1 else 1)
            base=q(v,weights)[1]
            adjusted=q(v,weights*mask)
            w.writerow([h,name,group,label,b[j],base,*adjusted])
            line.append([b[j],base,adjusted[1]])
        rows.append(line)
    for j,label in enumerate(['g','krad_s2','rad_s']):
        y,a,b=np.array(rows)[:,j].T
        baseline=np.array([np.median(np.delete(y,i)) for i in range(len(y))])
        print(h,label,'rho mixed/matched, MAE mixed/matched/sport median',*(round(float(t),3) for t in [spearmanr(y,a).statistic,spearmanr(y,b).statistic,*[np.abs(y-t).mean() for t in [a,b,baseline]]]))
