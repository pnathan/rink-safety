from rink import *
import json,math,multiprocessing as mp
from scipy.special import softmax
from scipy.stats import qmc
from functools import lru_cache
from scipy.signal import sosfiltfilt,butter
G=9.80665
H=68*.0254
M=225*.45359237
w=math.sqrt(2*G*.56*(H-.12)/(H*H*(.56**2+.30**2)))
cases=[(math.sqrt(2*G*H),0.,0.),(math.sqrt(2*G*H),2.,0.),(w*math.sqrt(H**2-.12**2),w*.12,-w)]
limits=[6,6,12,32,8,12,2,2,6,12,2]
def result(q):
    y=simulate(q)
    a,b=y[:,1:3].T
    linear=np.hypot(filt(a,1650),filt(b,1650))
    return np.array([linear.max()/G,abs(filt(y[:,3],300)).max(),abs(y[:,4]).max(),y[:,5].max(),y[:,6].max()/q['pad'],abs(y[:,15]).max()*180/math.pi])
def flat(q,v=5.42):
    y=simulate(q|dict(normal=v,spin=0,tangent=0,offset=0,neck=0,gravity=0,floorMass=1e8,support=0,floorDamp=0))
    return abs(filt(y[:,1],1650)).max()/G,y[:,5].max(),y[:,6].max()/q['pad']
def stats(a):
    return np.round(np.percentile(a,[5,50,95],axis=0).T,3).tolist()
def model(r):
    child=r['age']=='Child'
    slide='MIPS' in r['aim'].upper() or 'SPIN' in r['aim'].upper()
    start=base|dict(dt=4e-6,mass=r['mass']/1000,head=3.6 if child else 4.7)
    pts=r['pts']
    target=240-100*pts[9]/12
    # Marginalize an ensemble of possible liner profiles, not one inferred material.
    unit=qmc.Sobol(5,scramble=True,seed=853).random_base2(8)
    pool=[];peaks=[]
    for a,b,c,d,e in unit:
        p=start|dict(thickness=.019+.013*a,stress=(.32+1.95*b)*1e6,dense=.54+.13*c,pad=.004+.003*d,solid=.71+.26*e)
        g,z,pad=flat(p)
        if z<.97 and pad<1:
            pool.append(p);peaks.append(g)
    peaks=np.array(peaks)
    err=peaks-target
    if pts[9]==0:err=err.clip(max=0)
    if pts[9]==12:err=err.clip(min=0)
    weights=softmax(-.5*(err/6)**2)
    rng=np.random.default_rng(704)
    pick=np.searchsorted(np.cumsum(weights),(np.arange(96)+rng.random(96))/96)
    chosen=[pool[i] for i in pick]
    r['lab']=stats(peaks[pick])
    r['ess']=round(1/sum(weights**2),1)
    r['check']=[stats([flat(p,v)[0] for p in chosen]) for v in (3.96,6.26)]
    r['fit']=stats([[p['stress']/1e6,p['thickness']*1e3] for p in chosen])
    if child:return r
    out=[[] for _ in range(6)]
    # Variation score brackets the scale of site-to-site scatter, not its sign.
    sd=20-5*pts[10]
    for p in chosen:
        m=rng.uniform(4.1,5.1)
        p=p|dict(head=m,torso=M-m,inertia=rng.uniform(.018,.027),offset=rng.uniform(-.012,.012),
              friction=rng.uniform(.1,.5),neck=rng.uniform(.25,1.25),recovery=rng.uniform(.15,.35),
              inner=rng.uniform(.05,.18) if slide else rng.uniform(.18,.46),
              travel=.012 if slide else .004,tether=4500 if slide else 25000,
              stress=p['stress']*np.exp(np.clip(rng.normal(),-2,2)*2*sd/target))
        fm,st,da,co=rng.uniform(.8,1.2,4)
        for i,(v,t,o) in enumerate(cases):
            for j,f in enumerate(floors.values()):
                q=p|f|dict(normal=v,tangent=t,spin=o)
                q.update(floorMass=q['floorMass']*fm,support=q['support']*st,floorDamp=q['floorDamp']*da,contact=q['contact']*co)
                out[2*i+j].append(result(q))
    r['sims']=[]
    for a in out:
        x=np.array(a)
        ok=(x[:,3]<1)&(x[:,4]<1)&np.isfinite(x).all(1)
        r['sims'].append(dict(q=stats(x[ok]),invalid=int(sum(~ok)),deep=int(sum(x[:,3]>.8)),large=int(sum(x[:,5]>30))))
    return r
def work(r):
    path=Path('runs')/(r['url'].split('/')[-1]+'.json')
    if not path.exists():path.write_text(json.dumps(model(r),allow_nan=False))
if __name__=='__main__':
    print(cases)
    Path('runs').mkdir(exist_ok=True)
    with mp.Pool(6) as pool:pool.map(work,json.load(open('catalog.json')),chunksize=1)
