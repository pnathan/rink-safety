"""Linux replay from frozen inputs. No injury probabilities."""
import os,sys,math,json,csv
from pathlib import Path
import multiprocessing as mp
import numpy as np
from scipy.signal import butter,sosfiltfilt,lfilter,cont2discrete
from functools import lru_cache
here=Path(__file__).resolve().parent
root=here.parent
src=Path(os.environ.get('RINK_SRC',root/'restored')).resolve()/'rank'
sys.path[:0]=[str(src),str(root/'atlas')]
import rink,one,run,motor,sim,reference
from one import G,cases,base,floors
out=here/'generated';out.mkdir(exist_ok=True)
dt=.00002
# Laksari et al., PMC7175617, table 2, SI. x,y,z.
params=[(.016,322.1,1.024),(.024,493.2,1.824),(.022,562.6,1.320)]
@lru_cache(None)
def coeff(axis=1,stiff=1.,damp=1.,step=dt):
 I,k,c=params[axis]
 b,a,_=cont2discrete(([-1.],[1.,c*damp/I,k*stiff/I]),step,method='zoh')
 return b.ravel(),a
def angle(alpha,axis=1,stiff=1.,damp=1.,step=dt):
 return lfilter(*coeff(axis,stiff,damp,step),alpha)
@lru_cache(None)
def filt(hz):return butter(2,hz,fs=50000,output='sos')
def filter_signal(x,hz):return sosfiltfilt(filt(hz),x,axis=0)
def width(x):
 i=x.argmax()
 left=np.flatnonzero(x[:i]<.5*x[i]);right=np.flatnonzero(x[i:]<.5*x[i])
 return ((right[0] if len(right) else len(x)-i)+i-(1+left[-1] if len(left) else 0))*dt*1000
fields='g pitch_accel contact_kN head_resultant_kN head_torque_Nm pitch_lag_deg lag_ms lag20_deg width_ms pressure_scale_kPa stop large_angle late invalid early_angle_deg peak_g_ms'.split()
def response(p,frames=2000,trace=False,cut=300):
 y=rink.simulate(p,frames)
 a=np.hypot(*filter_signal(y[:,1:3],1650).T)
 alpha=filter_signal(y[:,3],cut)
 lag=angle(alpha)*180/np.pi
 if trace:return y,a,alpha,lag
 peak=np.argmax(abs(lag))
 strain=y[:,5].max();pad=y[:,6].max()/p['pad'];bag=y[:,16].max()/p['bag'] if p['mode'] else 0
 return np.array([max(a)/G,max(abs(alpha)),max(y[:,8])/1e3,max(a)*p['head']/1e3,max(abs(alpha))*p['inertia'],abs(lag[peak]),peak*.02,max(abs(lag[:1000])),width(a),max(a)*1040*.08/1000,strain>=.84 or bag>=.90,max(abs(y[:,15]))>np.pi/6,y[-1,8]>100,max(strain,pad,bag)>=1,max(abs(y[:1000,15]))*180/np.pi,np.argmax(a)*.02])
def pack(f):
 z=np.load(f);return z['inputs'],z['fields'].tolist()
@lru_cache(10)
def source(k):
 if k.startswith('a'):return pack(src/'adults'/(k[1:]+'.npz'))
 return pack(src/'runs'/('%02d.npz'%(32 if k=='b' else int(k[1:]))))
def recover(k,i):
 if k[0] in 'cmnv':
    if k[0] in 'cm':
        m=motor if k=='m2' else run
        u=latent(int(k[1]))[i]
        arg=(int(k[1]),u)
    else:
        m=sim;u=latent(3)[i]
        arg=(groups[k],u)
    saved=m.calc
    try:
        m.calc=lambda p:p
        v=m.draw(arg)
        return v[:4] if m==sim else v[3:7]
    finally:m.calc=saved
 data,names=source(k)
 d=dict(zip(names,data[i]));p={z:d[z] for z in base}
 if k=='b':p['thickness']=.022
 if k[0]=='a':
    fm,st,da,co=data[i,-4:]
 else:
    fm,st,da,gap,bk,bc=data[i,-6:];co=1
    p.update(gap=gap,bodyK=bk,bodyC=bc)
 result=[]
 for v,t,w in cases[::2]:
    for f in floors.values():
        q=p|f|dict(normal=v,tangent=t,spin=w)
        q.update(floorMass=q['floorMass']*fm,support=q['support']*st,floorDamp=q['floorDamp']*da,contact=q['contact']*co)
        result.append(q)
 return result
@lru_cache(None)
def latent(i):return np.load(src/(str(i)+'.npz'))['u'] if i<3 else sim.qmc.Sobol(31,scramble=True,seed=2091).random_base2(8)
groups={'n'+str(r['batch']):sim.key(r) for r in json.loads((root/'atlas/new.json').read_text()) if 'sim' in r}
groups.update({'v'+str(i):tuple(r['signature']) for i,r in enumerate(json.loads((root/'atlas/reference.json').read_text())['batches'])})
keys=['o'+str(i) for i in range(60)]+['a'+f.stem for f in sorted((src/'adults').glob('*.npz'))]+['b','c0','c1','m2']
def frames(k):return 4000 if k in ('o44','o45','o46','o47','o56') else 2000
def size(k):return 192 if k[0]=='a' else 1024 if k[0] in 'cm' else 256
def work(k):
 dest=out/(k+'.npy')
 if dest.exists():return
 z=np.array([[response(p,frames(k)) for p in recover(k,i)] for i in range(size(k))])
 assert np.isfinite(z).all() and z.shape==(size(k),4,len(fields)),k
 np.save(dest,z)
original=rink.run
if __name__=='__main__':
 for kl in [keys,list(groups)]:
    if kl!=keys:sim.continuous()
    with mp.get_context('fork').Pool(min(8,os.cpu_count() or 1)) as pool:
        for i,_ in enumerate(pool.imap_unordered(work,kl)):
            if i%10==0:print(i,len(kl),flush=True)
