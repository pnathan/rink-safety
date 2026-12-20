from pathlib import Path
root=Path(__file__).resolve().parent
base=root.parent/'bare'
def change(s,a,b):
 assert s.count(a)==1,a
 return s.replace(a,b)
s=(base/'head.cpp').read_text()
s=change(s,'w{0,p[7],0}','w{p[17],p[7],0}')
s=change(s,'Frame R;', '''Frame R;
 double co=cos(p[18]),si=sin(p[18]),th=p[19];
 R.y={0,co,si};R.z={0,-si,co};
 V init=R.local(w);
 L=R.world({I.x*init.x,I.y*init.y,I.z*init.z});
 double start=offset.y*si+sqrt(.078*.078*si*si+.10*.10*co*co);
 // Integrated pressure over a paraboloidal footprint, radius of curvature 90 mm.
 auto mat=[&](double x){
   double t=max(0.,x/th),m=max(0.,t-.25),q=max(0.,t-.50);
   double P=16.4*t*t+1.4*m*m+p[21]*q*q*q*q;
   return 2*3.14159265*.09*th*6894.757*p[20]*P+2e7*max(0.,x-.95*th);
 };''')
s=change(s,'h.z+r.z-.10-f','h.z+r.z-start-f')
s=change(s,'df+=dt*(N-kf*f-cf*df)/mf;f+=dt*df;', '''if(mf>0){
 double support=th>0?mat(f)*max(0.,1+p[22]*df/speed):kf*f+cf*df;
 df+=dt*(N-support)/mf; f+=dt*df;
 }''')
(root/'contact.cpp').write_text(s)
code=(base/'run.py').read_text().split('U=qmc.')[0].replace('head.cpp','contact.cpp').replace('head.so','contact.so').replace('np.array([us*1e-6,*p],float)','np.array([us*1e-6,*p,*([0]*7 if len(p)==16 else [])],float)')
exec(code)
# x runs along the spine toward crown. Positive roll from posterior toward side.
modes=[('drop',5.8203,0,0,0,0),('speed_only',6.5975,.4595,0,0,0),('pivot',6.5975,.4595,-3.829,0,0),('spin',6.5975,.4595,-3.829,6,0),('turned',6.5975,.4595,-3.829,0,30),('combined',6.5975,.4595,-3.829,6,30),('reverse',6.5975,.4595,-3.829,-6,30)]
U=qmc.Sobol(13,seed=310,scramble=True).random_base2(5)
def inputs(i,j,surface,mode):
 a,b,h,l,r,s,f,g,o,q,x,y,z=U[i]
 n,d,k=laws[j]
 _,v,t,w,spin,turn=modes[mode]
 mf,kf,c,T,delay=[(0,0,0,0,0),(8*(.8+.4*f),5e6*(.8+.4*g),2800*(.8+.4*o),0,0),(.04+.08*f,0,0,.0508,.025),(.04+.08*f,0,0,.03175,.015625)][surface]
 return [4.1+a,k*((3785+309*(2*b-1))/3785)**(n+1),n,d,v,t,w,.1+.4*h,.024*l-.012,.016*r-.008,.25+s,mf,kf,c,.02+.06*q+delay,G,spin,np.deg2rad(turn),T,1+1.5*x,300+1700*y,.4+1.4*z]
def simulate(p,us=2):
 y=run(p,us,ms=30)
 a=sosfiltfilt(sos,y[:,3:6],axis=0)
 return np.r_[metrics(y),np.max(abs(a),axis=0),np.max(y[:,7])/p[18] if p[18] else 0,y[-1,1]>100]
def job(arg):
 surface,mode,j=arg;rows=[];tests=[]
 for i in range(len(U)):
  p=inputs(i,j,surface,mode)
  z=simulate(p)
  assert np.isfinite(z).all()
  rows.append([surface,mode,j,i,*z])
  if i==0:tests.append(abs(simulate(p,1)[:4]/z[:4]-1))
 return rows,tests
if __name__=='__main__':
 from multiprocessing import get_context
 from itertools import product
 rows=[];tests=[]
 with get_context('fork').Pool(5) as pool:
  for r,t in pool.imap(job,product(range(4),range(len(modes)),range(9))):
   rows.extend(r);tests.extend(t)
 write('results.csv','surface mode law draw '+head+' axial pitch roll foam_fraction late',np.round(rows,6))
 print('max changes',np.max(tests,axis=0))
 Z=np.array(rows).reshape(4,len(modes),9,len(U),-1)
 for j,A in enumerate(Z):
  print(j,'max foam',A[...,17].max(),'late',A[...,18].mean(),'early torso',A[...,12].mean())
  print(np.median(A,axis=(1,2))[:,[4,5,6,7,9,10,14,15,16]].round(2))
