from replay import *
import time
def compare(key):
 path=here/'refitted/adults'/(key[1:]+'.npz')
 while not path.exists():time.sleep(1)
 for _ in range(20):
  try:
   x=np.load(path)['x'];break
  except Exception:time.sleep(1)
 old=np.load(out/(key+'.npy'))
 d=[]
 for j in range(4):
  y=x[:,j];ok=y[:,3:6].max(1)<1
  q=np.percentile(y[ok,:2],[5,50,95],axis=0)
  before=np.percentile(old[old[:,j,13]==0,j,:2],[5,50,95],axis=0)
  d.append([key,j,*q.T.flatten().round(3),*(q[1]-before[1]).round(4)])
 return d
with open(here/'refit.csv','w') as f:
 w=csv.writer(f);w.writerow('key case g05 g50 g95 alpha05 alpha50 alpha95 change_g change_alpha'.split())
 for key in keys:
  if key.startswith('a'):w.writerows(compare(key))
