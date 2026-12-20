from replay import *
print('stiff pivot | paired slip / fixed-range medians, then share lower | impulse residual 95th m/s')
for k in ['o6','apoc-octal-mips','as1-lifer','o32','o57']:
 r=[];err=[]
 for i in range(0,size(k),2):
  p=recover(k,i)[2]
  v=[]
  for mu,mm,K in [(.32,4,24500),(.115,11.5,6000)]:
   q=p|dict(inner=mu,travel=mm/1000,tether=K)
   z=response(q)
   if z[13]:break
   v.append(z[[0,1,5]])
   y=rink.simulate(q,2000)
   err.append(abs(y[-1,11]-q['normal']-q['gravity']*y[-1,0]+sum(y[:-1,1])*dt))
  if len(v)==2:r.append(v[1]/v[0])
 print(k,len(r),*np.median(r,axis=0).round(4),*np.mean(np.array(r)<1,axis=0).round(3),round(np.percentile(err,95),5))
