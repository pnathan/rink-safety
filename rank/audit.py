import json,numpy as np,csv
from scipy.stats import spearmanr
def q(x,w):
 i=np.argsort(x);z=w[i]/w.sum()
 return np.interp([.05,.5,.95],z.cumsum()-z/2,x[i])
def ok(x):return np.isfinite(x).all(-1)&(x[...,3:6]<1).all(-1)
rows=[]
for h in [0,1]:
 x=np.load(str(h)+'.npz')['x']
 for n,g,b in [r[1:] for r in json.load(open('lab.json')) if r[0]==h]:
    for level in range(3):
        w=sum(np.exp(-.5*((x[:,k,0]-np.mean(g))/18)**2)*ok(x[:,k]) for k in ([0] if h else [0,1]))
        if level>=1:w*=np.exp(-.5*((x[:,2,0]-b[0])/24)**2)
        if level>=2:w*=np.exp(-.5*((x[:,2,1]/1000-b[1])/2.5)**2)
        for j in range(level,3):
            v=x[:,2,j]/(1000 if j==1 else 1)
            rows.append([h,n,level,j,b[j],*q(v,w*ok(x[:,2]))])
for h in range(2):
 for level in range(3):
    for j in range(level,3):
        a,l,p,u=np.array([r[4:] for r in rows if r[0]==h and r[2:4]==[level,j]]).T
        baseline=[np.median(np.delete(a,i)) for i in range(len(a))]
        print(h,level,j,'rho mae baseline coverage',round(spearmanr(p,a).statistic,3),round(np.mean(abs(p-a)),2),round(np.mean(abs(baseline-a)),2),sum((a>=l)&(a<=u)))
with open('audit.csv','w') as f:
 w=csv.writer(f);w.writerow('sport name fit target measured q05 q50 q95'.split());w.writerows(rows)
