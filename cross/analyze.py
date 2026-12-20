import numpy as np,json
out=[]
for h,name,g,b in json.load(open('lab.json')):
 x=np.load(str(h)+'.npz')['x']
 ok=np.isfinite(x).all(2)&(x[:,:,3]<1)&(x[:,:,4]<1)
 def qs(v,w):
    i=v.argsort();a=w[i]/w.sum()
    return np.round(np.interp([.05,.5,.95],a.cumsum()-a/2,v[i]),1).tolist()
 row=[]
 for k in ([0] if h else [0,1]):
    w=np.exp(-.5*(((x[:,k,0]-np.mean(g))/18)**2+((x[:,2,0]-b[0])/24)**2+((x[:,2,1]/1000-b[1])/2.5)**2))*ok[:,k]*ok[:,2]
    test=qs(x[:,2,2],w)
    sims=[]
    for j in range(3,7):
        a=w*ok[:,j]
        sims.append([*[qs(x[:,j,i],a) for i in [0,1,2,7]],round(100*np.average(x[:,j,3]>.84,weights=w),1),round(100*(1-a.sum()/w.sum()),2),round(a.sum()**2/(a@a))])
    row.append([test,sims,qs(x[:,k,0],w),qs(x[:,2,1]/1000,w)])
 out.append([h,name,g,b,row])
 print(name,[(r[1][0][0],r[1][2][0][1],r[1][0][1][1],r[1][0][-1]) for r in row])
for h in [0,1]:
 for k in range(2-h):
    t=[(r[k][0],b[2]) for a,n,g,b,r in out if a==h]
    print(h,k,np.mean([abs(v[1]-b) for v,b in t]),sum(v[0]<=b<=v[2] for v,b in t))
json.dump(out,open('results.json','w'))
