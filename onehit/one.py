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
import os
from scipy.stats import spearmanr
from scipy.integrate import trapezoid
def calc(p,save=None):
    y=simulate(p,2000 if p['gravity']>0 else 1250)
    lin=np.hypot(*filt(y[:,1:3],1650).T)/G
    alpha=filt(y[:,3],300)
    if save:np.savetxt(save,np.c_[y,lin,alpha],fmt='%.7g',header=','.join(columns+['g','pitch_filtered']),delimiter=',',comments='')
    return np.array([max(lin),max(abs(alpha)),max(abs(y[:,4])),max(y[:,5]),max(y[:,6])/p['pad'],y[-1,16]/p['bag'] if p['mode'] else 0,
      max(abs(y[:,15]))*180/np.pi,max(y[:,8])/1000, np.sum(y[:,8]>100)*.02, y[-1,8]>100, np.argmax(lin)*.02])
from catalog import records
def profile(r,u):
    k=r['kind'];g=r['group'];slide=r['slip'];hockey=k=='hockey'
    def z(i,l,h):return float(l+(h-l)*u[i])
    mass={'Snow':(.35,.67),'Bike':(.22,.42),'Hockey':(.42,.7),'Downhill':(.85,1.25),'Skate':(.38,.56),'Airbag':(.38,.62)}.get(g,(.27,.49))
    thick=(.014,.030) if hockey else (.021,.035) if g=='Downhill' else (.018,.032)
    pad=z(4,.003,.007)
    p=base|dict(dt=4e-6,mass=r['mass']/1000 if r['mass'] else z(0,*mass),thickness=z(1,*thick),
       stress=z(2,.25,1.55)*1e6 if hockey else z(2,.28,2.45)*1e6,dense=z(3,.49,.69),pad=pad,solid=z(5,.72,.99),
       recovery=z(6,.42,.82) if hockey else z(6,.15,.35),inner=z(7,.04,.19) if slide else z(7,.16,.48),
       travel=z(8,.008,.015) if slide else z(8,.002,.006),tether=z(9,3000,9000) if slide else z(9,14000,35000),
       curvature=z(10,.09,.13),contact=z(11,8e6,12e6))
    if k=='oblique':
        shift=.001 if r['name'].startswith('Anon') else 0
        p.update(thickness=z(1,.025,.027)+shift-pad-(.0005 if shift else .00075),solid=1.)
    if k in ('bag','research','full','partial'):
        h=.12 if k=='research' else z(12,.085,.145) if k=='bag' else z(12,.055,.095)
        pr=z(13,64000,80000) if k=='research' else 56000 if k=='bag' else z(13,40000,80000)
        if k=='partial':h*=.4;pr*=.5
        p.update(bag=h,pressure=pr,area=z(14,.014,.040),beta=z(15,.28,.87),loss=z(16,.30,.85),mode=1 if k in ('bag','research') else 2)
        if p['mode']==1:p.update(thickness=h,mass=z(0,.18,.45),radius=.10)
    if k=='crush':
        h=int(r['name'][:2])/1000
        p.update(thickness=h,mass=z(0,.38,.63)+.004*(h*1e3-40),stress=z(2,.18,.56)*1e6,solid=z(5,.88,1.),radius=.098+h)
    if k=='vent':
        h=z(12,.024,.060)
        area=z(14,.006,.023)
        p.update(mode=1,thickness=h,bag=h,area=area,pressure=32*6894.757,beta=area*h/.0015,loss=z(16,.3,.85),radius=.10,inner=z(7,.09,.35))
    return p
def fitcalc(p,r,u):
    k=r['kind'];t=r['test']
    if not t:return [],0.
    q=p|dict(neck=0,head=4.7,floorMass=1e9,support=0,floorDamp=0,tangent=0,spin=0,offset=0,gravity=0)
    if k in ('imperial','vent'):
        q.update(normal=6.5/math.sqrt(2),tangent=6.5/math.sqrt(2),head=4.27,inertia=.024367,offset=.04*u[17]-.02,friction=.45+.30*u[18])
        a=calc(q)
        return list(a[[0,2,1]]),((a[0]-t[0])/10)**2+((a[1]-t[2])/1600)**2+100*(a[3]>=1 or a[4]>=1 or a[5]>=.90)
    if k=='ram':
        q=p|lab
        val=calc(q|dict(normal=3.8))[0]
        return [val],((val-t[0])/9)**2
    if k=='oblique':
        vv=[]
        for v in (4.8,6.2):
            q=p|dict(normal=v/2**.5,tangent=v/2**.5,spin=0,offset=.04*u[17]-.02,neck=1.,floorMass=1e9,friction=.45+.30*u[18],torso=1e9)
            vv.append(calc(q)[:2])
        vals=np.array(vv).T.flatten()
        return list(vals),sum(((vals-t)/[14,17,2400,2400])**2)
    speed=[4.5,4.7,5.42][min(2,int(u[17]*3))] if k=='bike' else [4.7,5.42][int(u[17]*2)]
    y=calc(q|dict(normal=speed))
    return [y[0],speed],((y[0]-np.mean(t))/(6 if k=='bag' else 14))**2+100*(int(y[3]>=1 or y[4]>=1 or y[5]>=.90))
def quant(a):
    return np.round(np.percentile(a,[5,50,95],axis=0).T,3).tolist()
def work(r):
    idx=records.index(r);path=Path('runs')/('%02d.json'%idx)
    if path.exists():return
    U=qmc.Sobol(19,scramble=True,seed=4893).random_base2(10)
    P=[profile(r,u) for u in U]
    fits,cost=zip(*(fitcalc(p,r,u) for p,u in zip(P,U)))
    weight=softmax(-np.array(cost)*.5)
    rng=np.random.default_rng(47);n=256
    picks=np.searchsorted(weight.cumsum(),(np.arange(n)+rng.random(n))/n)
    r=r.copy();r['ess']=round(1/(weight@weight),1);r['fit']=quant(np.array(fits)[picks]) if r['test'] else []
    if r['kind']=='ram':r['check']=quant([calc(P[i]|lab|dict(normal=6.2))[0] for i in picks])
    out=[[] for _ in range(12)];params=[]
    bodyseq=qmc.Sobol(3,scramble=True,seed=105).random_base2(8)
    for j,i in enumerate(picks):
        p=P[i].copy()
        m=rng.uniform(4.1,5.1);factor=rng.uniform(.78,1.22)
        p.update(head=m,torso=M-m,inertia=rng.uniform(.018,.027),offset=rng.uniform(-.012,.012),neck=rng.uniform(.25,1.25),
          friction=rng.uniform(.1,.5),stress=p['stress']*factor)
        fm,st,da=rng.uniform(.8,1.2,3)
        gap=.02+.06*bodyseq[j,0]+p['bag']
        bk=1.4e5+2.6e5*bodyseq[j,1];bc=1400+2200*bodyseq[j,2]
        params.append(list(p.values())+[fm,st,da,gap,bk,bc])
        for ci,(v,t,o) in enumerate([cases[0],cases[2]]):
          for fi,f in enumerate(floors.values()):
            q=p|f|dict(normal=v,tangent=t,spin=o)
            q.update(floorMass=q['floorMass']*fm,support=q['support']*st,floorDamp=q['floorDamp']*da)
            for ni in range(3):
                if ni==1:q.update(neck=0)
                if ni==2:q.update(neck=p['neck'],gap=gap,bodyK=bk,bodyC=bc)
                out[ci*6+fi*3+ni].append(calc(q))
    r['sims']=[]
    for arr in out:
        x=np.array(arr);ok=(x[:,3]<1)&(x[:,4]<1)&(x[:,5]<1)&np.isfinite(x).all(axis=1)
        r['sims'].append(dict(q=quant(x[ok]) if ok.any() else None,invalid=int(sum(~ok)),deep=int(sum(x[:,5]>=.9) if P[0]['mode']==1 else sum(x[:,3]>.8)),stop=int(sum(x[:,5]>=.9)),large=int(sum(x[:,6]>30)),late=int(sum(x[:,9]))))
    np.savez_compressed('runs/%02d.npz'%idx,results=out,inputs=params,fields=list(base)+['deckMassFactor','supportFactor','deckDampFactor','delayGap','delayK','delayC'])
    path.write_text(json.dumps(r,allow_nan=False))
if __name__=='__main__':
    Path('runs').mkdir(exist_ok=True)
    with mp.Pool(6) as pool:pool.map(work,records[::-1],chunksize=1)
