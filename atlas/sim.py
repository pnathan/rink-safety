"""Paired sensitivity ensembles. Run with OPENBLAS_NUM_THREADS=1 python atlas/sim.py."""
from pathlib import Path
import os,sys,json,multiprocessing
root=Path(__file__).resolve().parent
sys.path.insert(0,str(root.parent/'rank'))
from one import calc,profile,cases,M,floors,qmc,np
# Unknown mass (g), crushable thickness (mm), effective stress (MPa), recovery
family={
'light':[180,650,18,32,.28,2.45,.15,.45],
'water':[350,800,12,27,.25,1.55,.3,.8],
'surf':[260,365,12,27,.25,1.55,.3,.8],
'skate':[380,560,18,32,.28,2.45,.15,.35],
'full':[750,1350,21,35,.28,2.45,.15,.35],
'grid':[1700,2300,20,42,.25,1.55,.42,.82],
'team':[550,1450,14,30,.25,1.55,.42,.82],
'bat':[350,750,12,28,.25,1.55,.30,.75],
'riding':[350,700,18,38,.28,2.45,.15,.35],
'motor':[1200,2000,23,55,.28,2.45,.15,.35]}
records=json.loads((root/'catalog.json').read_text())
def key(r):return (r['family'],r['mass'],r['slip'],bool(r.get('rear')))
def parameters(k,u):
 f,m,slip,sharp=k
 a,b,c,d,e,g,l,h=family[f]
 p=profile(dict(kind='spec',group='Bike',mass=m,slip=slip),u)
 p.update(mass=(m or a+(b-a)*u[0])/1000,thickness=(c+(d-c)*u[1])/1000,
          stress=(e+(g-e)*u[2])*1e6,recovery=l+(h-l)*u[6],dt=2e-6)
 if f in ('motor','grid'):p.update(radius=.135,curvature=.105+.045*u[10])
 return p
def draw(arg):
 k,u=arg
 p=parameters(k,u)
 lab=[]
 if k[3]:
    q=p|dict(neck=0,head=4.7,floorMass=1e9,support=0,floorDamp=0,tangent=0,spin=0,offset=0,gravity=0)
    for v in (6.,7.5,8.5):lab.append(calc(q|dict(normal=v)))
 m=4.1+u[19]
 p.update(head=m,torso=M-m,inertia=.018+.009*u[20],offset=.024*u[21]-.012,
          neck=.25+u[22],friction=.1+.4*u[23],stress=p['stress']*(.78+.44*u[24]),
          gap=.02+.06*u[25],bodyK=140000+260000*u[26],bodyC=1400+2200*u[27])
 res=[]
 for v,t,o in cases[::2]:
    for f in floors.values():
        r=p|f|dict(normal=v,tangent=t,spin=o)
        for j,z in enumerate(['floorMass','support','floorDamp']):r[z]*=.8+.4*u[28+j]
        res.append(calc(r))
 return np.array(res+lab)
def ok(x):return np.isfinite(x).all(-1)&(x[...,3:6]<1).all(-1)
def summary(x):
 # Do not fit helmet response to colour codes. Test compatibility independently.
 out=[]
 for y in x[:,:4].transpose(1,0,2):
    good=ok(y);z=y[good]
    out.append([np.percentile(z[:,j],[5,50,95]).round(2).tolist() for j in (0,1,2,7)]+
      [round(100*v,2) for v in [1-good.mean(),(y[:,3]>=.84).mean(),(z[:,6]>30).mean(),z[:,9].mean()]])
 check=[]
 for y in x[:,4:].transpose(1,0,2):
    valid=ok(y)
    check.append([int(valid.sum()),int(((y[:,0]<=275)&valid).sum()),round(float(np.median(y[valid,0])),1)])
 return dict(sim=out,check=check)
def continuous():
 # Change only this run. Keep the historical solver and its replay intact.
 import subprocess,tempfile,ctypes as ct,rink
 src=(Path(rink.__file__).parent/'mechanics.cpp').read_text()
 assert src.count('M>1.4?.04:.16*M')==1
 src=src.replace('M>1.4?.04:.16*M','min(.16*M,.040)')
 with tempfile.TemporaryDirectory() as d:
    lib=d+'/new.so'
    subprocess.run(['g++','-std=c++17','-O3','-shared','-fPIC','-x','c++','-','-o',lib],input=src,text=True,check=True)
    fun=ct.CDLL(lib).run
    fun.argtypes=rink.run.argtypes
    fun.restype=None
    rink.run=fun
if __name__=='__main__':
 step='--step' in sys.argv
 if not step: continuous()
 U=qmc.Sobol(31,scramble=True,seed=2091).random_base2(8)
 keys=list(dict.fromkeys(key(r) for r in records if r['family']!='skip'))
 results={}
 target=root/("step.json" if step else "new.json")
 if "--extend" in sys.argv:
    for r in json.loads(target.read_text()):
        if "batch" in r:results[key(r)]={n:r[n] for n in ("batch","sim","check")}
 with multiprocessing.get_context('fork').Pool(min(6,os.cpu_count() or 1)) as pool:
    for i,k in enumerate(keys):
        if k in results:continue
        a=np.array(pool.map(draw,[(k,u) for u in U],chunksize=8))
        assert np.isfinite(a).all()
        results[k]=dict(batch=i,**summary(a))
        print(i,k,results[k]['check'],flush=True)
 out=[r|results.get(key(r),{}) for r in records]
 (root/('step.json' if step else 'new.json')).write_text(json.dumps(out,allow_nan=False,ensure_ascii=False))
