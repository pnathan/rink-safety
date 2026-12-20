from run import *
rows=[]
for s in range(4):
 for mode in [2,5,6]:
  for j in range(9):
   for i in range(0,32,8):
    p=inputs(i,j,s,mode)
    b=metrics(run(p))
    for kind,idx,val in [('60ms',0,0),('smooth',7,0),('grip',7,.65),('gap',14,p[14]-(.025 if s==2 else .015625 if s==3 else 0)),('neckHalf',10,p[10]*.5)]:
     q=p.copy()
     if idx:q[idx]=val
     z=metrics(run(q,ms=60 if not idx else 30))
     rows.append([s,mode,j,i,kind,*np.round(z[:4]/b[:4],5)])
write('stress.csv','surface mode law draw test force_ratio g_ratio angular_ratio lag_ratio',rows)
for s in range(4):
 for test in ['60ms','smooth','grip','gap','neckHalf']:
  r=np.array([t[5:] for t in rows if t[0]==s and t[4]==test])
  print(s,test,np.median(r,axis=0).round(3),np.percentile(r[:,3],95).round(3))
