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
    return np.array([linear.max()/G,abs(filt(y[:,3],300)).max(),abs(y[:,4]).max(),y[:,5].max(),y[:,6].max()/q['pad'],abs(y[:,15]).max()*180/math.pi,y[:,8].max()/1000,y[:,1].max()*q["head"]/1000,(y[:,8]>100).sum()*.02,linear.max()*q["head"]/1000,np.sum(y[:,8])*.00002])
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
    unit=qmc.Sobol(5,scramble=True,seed=853).random_base2(9)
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
    pick=np.searchsorted(np.cumsum(weights),(np.arange(192)+rng.random(192))/192)
    chosen=[pool[i] for i in pick]
    r['lab']=stats(peaks[pick])
    r['ess']=round(1/sum(weights**2),1)
    r['check']=[stats([flat(p,v)[0] for p in chosen]) for v in (3.96,6.26)]
    r['fit']=stats([[p['stress']/1e6,p['thickness']*1e3] for p in chosen])
    if child:return r
    out=[[] for _ in range(8)]
    ang=[]
    # Simplified oblique comparison to the independent lab. No athlete mass here.
    for p in chosen:
        off=rng.uniform(.005,.025)
        drag=rng.uniform(.45,.75)
        shear=rng.uniform(.04,.19) if slide else rng.uniform(.16,.48)
        travel=rng.uniform(.008,.015) if slide else rng.uniform(.002,.006)
        tether=rng.uniform(3000,9000) if slide else rng.uniform(14000,35000)
        test=p|dict(normal=math.sqrt(2*G*1.4),tangent=25/3.6,spin=0,head=4.45,
            floorMass=1e8,torso=1e9,friction=drag,inner=shear,travel=travel,tether=tether)
        ang.append(np.mean([result(test|dict(offset=b))[1] for b in [-off,off]]))
        p.update(inner=shear,travel=travel,tether=tether)
    ang=np.array(ang)
    risk=1+98/(1+(8000/ang)**4)
    proj=32*np.clip((96.6-risk)/21.6,0,1)
    r['angularBefore']=stats(proj)
    # Broad discrepancy allowance, quarter of the available score. Avoid exact inversion.
    wt=softmax(-.5*((proj-pts[3])/8)**2)
    r['angularESS']=round(1/sum(wt**2),1)
    ii=np.searchsorted(np.cumsum(wt),(np.arange(len(wt))+rng.random(len(wt)))/len(wt))
    r['angularAfter']=stats(proj[ii])
    r['coupledLab']=stats(peaks[pick[ii]])
    # Sensitivity to high-speed data, treating the unknown kerb component as nuisance.
    high=np.asarray([flat(p,6.26)[0] for p in chosen])[ii]
    flatpts=np.clip((300-high)*.12,0,12)
    discrepancy=np.maximum(0,abs(pts[5]-flatpts/2-3)-3)
    high_weights=softmax(-.5*(discrepancy/1.0)**2)
    r['highESS']=round(1/sum(high_weights**2),1)
    chosen=[chosen[i] for i in ii]
    # Variation score brackets the scale of site-to-site scatter, not its sign.
    sd=20-5*pts[10]
    for p in chosen:
        m=rng.uniform(4.1,5.1)
        p=p|dict(head=m,torso=M-m,inertia=rng.uniform(.018,.027),offset=rng.uniform(-.012,.012),
              friction=rng.uniform(.1,.5),neck=rng.uniform(.25,1.25),recovery=rng.uniform(.15,.35),
              stress=p['stress']*np.exp(np.clip(rng.normal(),-2,2)*2*sd/target))
        fm,st,da,co=rng.uniform(.8,1.2,4)
        for i,(v,t,o) in enumerate(cases):
            for j,f in enumerate(floors.values()):
                q=p|f|dict(normal=v,tangent=t,spin=o)
                q.update(floorMass=q['floorMass']*fm,support=q['support']*st,floorDamp=q['floorDamp']*da,contact=q['contact']*co)
                out[2*i+j].append(result(q))
                if i==0:out[6+j].append(result(q|dict(neck=0)))
    r['sims']=[]
    for a in out:
        x=np.array(a)
        ok=(x[:,3]<1)&(x[:,4]<1)&np.isfinite(x).all(1)
        # Report alternate model medians, leaving the main ensemble unchanged.
        def weighted_med(y):
            order=np.argsort(y)
            wts=high_weights[ok][order]
            return y[order[np.searchsorted(np.cumsum(wts),wts.sum()/2)]]
        alt=[round(float(weighted_med(v)),3) for v in x[ok,:4].T]
        r['sims'].append(dict(alt=alt,q=stats(x[ok]),invalid=int(sum(~ok)),deep=int(sum(x[:,3]>.8)),large=int(sum(x[:,5]>30))))
    if r['typ'].startswith('Skate'):
        Path('draws').mkdir(exist_ok=True)
        np.savez_compressed(Path('draws')/(r['url'].split('/')[-1]+'.npz'),cases=np.array(out))
    return r
def work(r):
    path=Path('runs')/(r['url'].split('/')[-1]+'.json')
    if not path.exists():path.write_text(json.dumps(model(r),allow_nan=False))
if __name__=='__main__':
    print(cases)
    Path('runs').mkdir(exist_ok=True)
    with mp.Pool(6) as pool:pool.map(work,json.load(open('catalog.json')),chunksize=1)
