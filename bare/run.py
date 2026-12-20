from pathlib import Path
import numpy as np,ctypes as ct,subprocess,csv
from scipy.signal import butter,sosfiltfilt,lfilter,cont2discrete
from scipy.optimize import brentq
from scipy.stats import qmc
root=Path(__file__).resolve().parent
so=root/'head.so'
subprocess.run(['g++','-O3','-fPIC','-shared','-std=c++17',str(root/'head.cpp'),'-o',str(so)],check=True)
solve=ct.CDLL(str(so)).solve
solve.argtypes=[np.ctypeslib.ndpointer(dtype='float64',flags='C_CONTIGUOUS')]*2+[ct.c_int]*2
solve.restype=None
G=9.80665
def run(p,us=2,ms=30):
 y=np.empty((int(ms*50),15))
 assert 20%us==0
 solve(np.array([us*1e-6,*p],float),y,len(y)*(20//us),20//us)
 return y
def lab(k,n,d,v=1.71):
 return [2*4.8/1.71**2,k,n,d,v,0,0,0,0,0,0,1e12,0,0,1e6,G]
def fit(n,d):
 return brentq(lambda k:run(lab(k,n,d),ms=10)[:,1].max()-3785,1e4,1e7*1000**(n-1))
def write(name,header,rows):
 with (root/name).open('w') as f:
  w=csv.writer(f);w.writerow(header.split());w.writerows(rows)
laws=[(n,d,fit(n,d)) for n in (1,1.5,2) for d in (.4,1.2,2.4)]
checks=[]
for n,d,k in laws:
 y=run(lab(k,n,d,2.42),ms=12)
 assert abs(y[-1,9]-2.42-G*y[-1,0]+y[-1,10]/lab(k,n,d)[0])<1e-8
 assert np.max(abs(y[:,3:6]))<1e-9
 checks.append([n,d,k,max(y[:,1]),100*(max(y[:,1])/5775-1),max(y[:,6])*1000])
write('check.csv','power loss K heldout_N error_pct compression_mm',checks)
print(np.round(checks,2))
sos=butter(2,300,fs=50000,output='sos')
filters=[cont2discrete(([-1],[1,c/I,k/I]),2e-5)[:2] for I,k,c in [(.022,562.6,1.32),(.024,493.2,1.824),(.016,322.1,1.024)]]
# longitudinal brain oscillator inertia per Laksari, distinct from head inertia
def metrics(y):
 a=sosfiltfilt(sos,y[:,3:6],axis=0)
 theta=np.array([lfilter(b.ravel(),c,z) for (b,c),z in zip(filters,a.T)])
 norm=lambda x:np.linalg.norm(x,axis=1)
 peak=np.argmax(y[:,1])
 return np.array([max(y[:,1])/1000,max(y[:,2])/G,max(norm(a)),np.degrees(max(norm(theta.T))),max(y[:,6])*1000,max(y[:,7])*1000,y[peak,0]*1000,y[-1,10],max(y[:peak+1,8])>0,np.argmax(norm(theta.T))>=len(y)-50])
head='force_kN raw_g angular_rad_s2 lag_deg compression_mm floor_mm peak_ms impulse_Ns torso_before_peak lag_at_end'
U=qmc.Sobol(10,seed=310,scramble=True).random_base2(7)
rows=[];test=[];params=[]
for case,(v,t,w) in enumerate([(np.sqrt(2*G*68*.0254),0,0),(6.5975,.4595,-3.829)]):
 for floor,(m,kf,c) in enumerate([(8,5e6,2800),(5,1e6,1100)]):
  for j,(n,d,k) in enumerate(laws):
   for i,(a,b,h,l,r,s,f,g,o,q) in enumerate(U):
    p=[4.1+a,k*((3785+309*(2*b-1))/3785)**(n+1),n,d,v,t,w,.1+.4*h,.024*l-.012,.016*r-.008,.25+s,m*(.8+.4*f),kf*(.8+.4*g),c*(.8+.4*o),.02+.06*q,G]
    y=run(p);z=metrics(y)
    assert np.isfinite(z).all() and min(y[:,1])>=0 and min(np.diff(y[:,11]))>=-1e-9
    rows.append([case,floor,j,i,*z])
    if i==0:
     test.append(abs(metrics(run(p,1))[:4]/z[:4]-1))
     if j==4:write('trace%d%d.csv'%(case,floor),'s N specific_ms2 ax ay az compression_m floor_m torso_N vz impulse_Ns dissipation_partial_J omega_norm neck_N head_z',y[::5])
    if i==1:
     for mode,idx,val in [('free',10,0),('noBodySupport',14,1e6),('smooth',7,0)]:
      u=p.copy();u[idx]=val
      params.append([case,floor,j,mode,*metrics(run(u))[:4]/z[:4]])
write('runs.csv','case floor law draw '+head,rows)
write('sensitivity.csv','case floor law mode force_ratio g_ratio angular_ratio lag_ratio',params)
print('max step',np.max(test,axis=0))
for i in range(4):
 z=np.array(rows).reshape(4,9,128,-1)[i,:,:,4:]
 print(i,'ranges',np.percentile(z,[5,50,95],axis=(0,1)).round(2),'warnings',z[:,:,-2:].mean((0,1)))
# Symmetry, elastic rebound and step convergence.
p=lab(laws[4][2],1.5,0)
p[-1]=0
y=run(p,ms=12)
assert abs(y[-1,9]/p[4]+1)<.001
p[4]=1.71;p[9]=.008;p[7]=.28
a=run(p);p[9]*=-1;b=run(p)
assert np.allclose(a[:,1],b[:,1]) and np.allclose(a[:,3],-b[:,3]) and max(abs(a[:,3]))>10
assert np.max(test)<.002
assert abs(max(run(lab(laws[4][2],1.5,1.2))[:,1])-3785)<1
print('checks passed')
