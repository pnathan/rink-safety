from model import *
from multiprocessing import get_context
from itertools import product
dt=5e-5
# skull axes anterior (coronal rotation), lateral (pitch), superior (axial)
filters=[cont2discrete(([-1],[1,c/I,k/I]),dt)[:2] for I,k,c in [(.016,322.1,1.024),(.024,493.2,1.824),(.022,562.6,1.320)]]
def norm(x):return np.linalg.norm(x,axis=1)
def filt(x,hz):return sosfiltfilt(butter(2,hz,fs=1/dt,output='sos'),x,axis=0)
def process(args):
 i,s,t,n,us,soft=args[:6]
 z=trial(*args)
 hit=np.flatnonzero(z[:,7]>0)
 idx=hit[0] if len(hit) else -1
 th=z[idx,0]
 b=z[:,8].astype(int)
 def event(mask):
  ids=np.flatnonzero(b&mask)
  return (th-z[ids[0],0])*1000 if len(ids) else None
 ev=[event(m) for m in [1,2,4,8]]
 first=max([(v,k) for v,k in zip(ev,['pelvis','back','shoulder','leg']) if v is not None]+([(0,'head')] if len(hit) else [(-1e6,'none')]))[1]
 time=np.arange(0,z[-1,0],dt)
 vel=np.stack([np.interp(time,z[:,0],z[:,j]) for j in range(1,7)],axis=1)
 acc=np.gradient(vel,dt,axis=0)
 lin=norm(filt(acc[:,:3]+[0,0,9.80665],1650))/9.80665
 alpha=filt(acc[:,3:],300)
 omega=filt(vel[:,3:],300)
 dw=norm(omega[200:]-omega[:-200])
 theta=np.degrees(np.stack([lfilter(num.ravel(),den,x) for (num,den),x in zip(filters,alpha.T)],axis=1))
 lag=norm(theta)
 pre=time<th-.001
 if len(args)==6 and i==0 and s==1 and us==20 and soft==1:
  write(f'history{t}{n}.csv','relative_ms g alpha_x alpha_y alpha_z theta_x theta_y theta_z',np.c_[(time-th)*1000,lin,alpha,theta][(time>th-.08)&(time<th+.09)][::4].round(5))
 return [*args,first,int(len(hit)>0),*ev,th if len(hit) else None,-z[idx,3] if len(hit) else None,np.linalg.norm(z[idx,1:3]) if len(hit) else None,np.degrees(z[idx,19]) if len(hit) else None,z[:,7].max()/1000,max(lin),max(norm(alpha)),max(dw),max(lag),*abs(theta).max(0),max(lag[pre]),(time[lag.argmax()]-th)*1000,z[:,9].max()*1000,max(norm(omega)),max(lin[pre]),np.degrees(max(abs(z[:,18])))]
def write(name,cols,rows):
 with (root/name).open('w') as f:
  w=csv.writer(f);w.writerow(cols.split())
  for row in rows:w.writerow([round(float(v),6) if isinstance(v,(float,np.floating)) else v for v in row])
cols='draw surface twist active us softness first hit pelvis_lead back_lead shoulder_lead leg_lead head_s down_ms horizontal_ms torso_deg force_kN g alpha dw10 lag coronal sagittal axial lag_pre peak_lag_ms floor_mm omega pre_g neck_max_deg'
if __name__=='__main__':
 compile_engine()
 with get_context('fork').Pool(6) as pool:
  main=list(product(range(64),range(3),range(2),range(2),[20],[1]))
  checks=[(i,s,t,n,us,soft) for i,s,t,n,_,_ in main if i%8==0 for us,soft in [(10,1),(20,.7),(20,1.4)]]+[(i,1,-1,0,20,1) for i in range(0,64,8)]
  for name,jobs in [('main',main),('checks',checks)]:
   write(name+'.csv',cols,pool.map(process,jobs,chunksize=3))
