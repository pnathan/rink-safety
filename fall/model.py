from pathlib import Path
import numpy as np,mujoco as mj,ctypes as ct,subprocess
from scipy.stats import qmc
from scipy.signal import butter,sosfiltfilt,lfilter,cont2discrete
import csv
root=Path(__file__).resolve().parent
def compile_engine():
 d=Path(mj.__file__).parent
 subprocess.run(['g++','-O3','-std=c++17','-shared','-fPIC',str(root/'engine.cpp'),'-I'+str(d/'include'),str(next(d.glob('libmujoco.so.*'))),'-Wl,-rpath,'+str(d),'-o',str(root/'engine.so')],check=True)
def xml(s,neck,leg,soft):
 # kg, m. Arms held against trunk. Body mass includes skates.
 def joint(name,axis,k,c,lo,hi,pos='0 0 0'):
  return f'<joint name="{name}" pos="{pos}" axis="{axis}" stiffness="{k}" damping="{c}" range="{lo} {hi}" solreflimit=".004 1"/>'
 def ball(x,y,z,r,tag):
  return f'<geom pos="{x} {y} {z}" type="sphere" size="{r}" user="{tag}" mass="0"/>'
 def mass(m,pos,I):return f'<inertial pos="{pos}" mass="{m}" diaginertia="{I}"/>'
 Y='0 1 0';X='1 0 0';Z='0 0 1'
 legs=''
 for j in (-1,1):
  legs+=f'<body name="thigh{j}" pos="0 {j*.098} 0">'+joint('hip'+str(j),Y,180*leg,16,-1.8,.28)+mass(12,'0 0 -.19','.24 .24 .052')+ball(0,0,-.27,.083,8)
  legs+='<body pos="0 0 -.425">'+joint('knee'+str(j),Y,100*leg,10,-.025,2.1)+mass(5,'0 0 -.18','.081 .081 .015')+ball(0,0,-.31,.059,8)
  legs+='<body pos="0 0 -.42">'+joint('ankle'+str(j),Y,110*leg,6,-.45,.45)+mass(2,'0 0 -.04','.009 .021 .019')
  legs+=''.join(f'<geom type="sphere" size=".04" pos="{x} 0 -.07" mass="0" user="16" friction=".025 .001 .001" priority="2" solref=".004 1"/>' for x in [-.075,.105])+'</body></body></body>'
 tau=[.006,.008,.021][s]*soft
 pelvis=225*.45359237-38-4.6-43
 return f'''<mujoco><compiler angle="radian"/><size nuser_geom="1"/><option timestep=".0002" gravity="0 0 -9.80665" integrator="Euler" iterations="30"/>
 <default><geom contype="2" conaffinity="1" solref="{tau} 1" solimp=".6 .88 .02" friction=".45 .002 .001"/></default>
 <worldbody><geom type="plane" size="5 5 .1" contype="1" conaffinity="2" user="0"/>
 <body name="pelvis"><freejoint/>{mass(pelvis,'0 0 .03','.26 .20 .26')}{ball(-.035,0,0,.125,1)}{legs}
 <body name="thorax" pos="0 0 .12">{joint('bend',Y,175,16,-.36,.75)}{joint('side',X,140,12,-.45,.45)}{joint('turn',Z,60,6,-.9,.9)}
 {mass(43,'0 0 .23','1.63 1.23 .83')}{ball(-.015,0,.2,.122,2)}
 {ball(0,.17,.385,.097,4)}{ball(0,-.17,.385,.097,4)}
 <body name="head" pos="0 0 .537">{joint('neck',Y,32*neck,1.4*neck,-.75,.9,'0 0 -.105')}{joint('tilt',X,26*neck,1.2*neck,-.6,.6,'0 0 -.105')}{joint('yaw',Z,18*neck,1*neck,-1,1,'0 0 -.105')}
 {mass(4.6,'0 0 0','.022 .0242 .0159')}</body></body></body></worldbody></mujoco>'''
U=qmc.Sobol(14,seed=2026).random_base2(6)
laws=np.loadtxt(root.parent/'bare/check.csv',delimiter=',',skiprows=1)
def trial(i,s,twist,tuck,us=20,soft=1,variant=0):
 a,b,c,e,f,g,h,j,k,l,o,r,t,u=U[i]
 desc=xml(s,.65+.7*a,.65+.8*b,soft)
 if variant==1:
  slides="".join(f'<joint type="slide" axis="{axis}" stiffness="85000" damping="750" range="-.025 .025" solreflimit=".002 1"/>' for axis in ["1 0 0","0 1 0","0 0 1"])
  desc=desc.replace('<joint name="neck"',slides+'<joint name="neck"')
 if variant==2:desc=desc.replace('.385" type="sphere" size="0.097"','.385" type="sphere" size="0.077"')
 if variant==3:desc=desc.replace('.385" type="sphere" size="0.097"','.385" type="sphere" size="0.117"')
 if variant:assert desc!=xml(s,.65+.7*a,.65+.8*b,soft)
 model=mj.MjModel.from_xml_string(desc);d=mj.MjData(model)
 assert abs(model.body_mass.sum()-225*.45359237)<1e-6
 lean=.16+.18*c;rate=.45+1.15*e
 d.qpos[:7]=[0,0,.955,np.cos(lean/2),0,-np.sin(lean/2),0]
 for side in ['-1','1']:d.joint('ankle'+side).qpos[0]=lean
 mj.mj_forward(model,d)
 d.qpos[2]+=.04-min(d.geom_xpos[idx,2] for idx in range(model.ngeom) if model.geom_user[idx,0]==16)
 d.qvel[:6]=[-.955*np.cos(lean)*rate,0,-.955*np.sin(lean)*rate,0,-rate,0]
 for side in ['-1','1']:d.joint('ankle'+side).qvel[0]=rate
 n,D,K=laws[int(9*f),:3]
 p=np.array([us*1e-6,.024*g-.012,K,n,D,.1+.4*h,.08+.14*j,tuck*(9+9*k),twist*(24+21*l),s,1+1.5*o,300+1700*r,.4+1.4*t])
 z=np.empty((145000,20))
 fn=ct.CDLL(str(root/'engine.so')).simulate
 fn.argtypes=[ct.c_void_p]*4+[ct.c_int]
 count=fn(model._address,d._address,p.ctypes.data,z.ctypes.data,len(z))
 z=z[:count]
 assert count<145000 and np.isfinite(z).all() and np.all(np.diff(z[:,0])>0)
 return z
if __name__=='__main__':
 compile_engine()
 for i in range(3):
  for twist in [0,1]:
   for tuck in [0,1]:
    z=trial(i,1,twist,tuck)
    hit=z[z[:,7]>0]
    print(i,twist,tuck,z[-1,0],z[:,7].max(),hit[0,[0,3,18,19]] if len(hit) else '-',z[:,11].min(),z[:,18].min(),z[:,18].max())
