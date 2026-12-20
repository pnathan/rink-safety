import numpy as np,json
x=np.load('sweep.npy'); b=np.load('bench.npy')
lab={'150 VTX / Poron':[92,7460],'150 VN':[94,6460],'150 3D':[109,8350],'85':[94,7270],'65':[105,6830]}
def summarize(y,w):
 ok=np.isfinite(y).all(1)&(y[:,3]<1)&(y[:,4]<1)
 a=w[ok];a=a/a.sum()
 def q(v):
    i=v.argsort()
    return np.interp([.05,.5,.95],a[i].cumsum()-a[i]/2,v[i]).round().astype(int).tolist()
 return [q(y[ok,j]) for j in (0,1,2)]+[round(100*np.average(y[:,3]>.84,weights=w)),int(sum(~ok)),round(1/(a@a))]
out=[]
for s in [0,.10,.20]:
 data={}
 for n,v in {'Shared hockey baseline':None,**lab}.items():
    w=np.ones(len(b))
    if s and v:
        err=np.log(b/np.median(b,axis=0))-np.log(v/np.median(list(lab.values()),axis=0))
        w=np.exp(-.5*((err/s)**2).sum(1))
    data[n]=[[summarize(y,w) for y in row] for row in x]
    if s==.2:print(n,data[n][0][1],data[n][1][1][0])
 out.append(data)
open('RE-AKT.html','w').write(open('template').read().replace('DATAHERE',json.dumps(out)))
