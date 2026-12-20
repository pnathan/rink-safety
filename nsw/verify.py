from model import *
from scipy.integrate import trapezoid
from scipy.stats import spearmanr
import glob
def verify_all():
    D=[json.load(open(f)) for f in sorted(glob.glob('runs/*.json'))]
    adults=[r for r in D if r['age']=='Adult']
    for r in D:
        assert abs(sum(r['pts'])-r['score'])<.56 or r['flag'] or r['name'] in ('Giro Agilis MIPS','Specialized Tactic 4 MIPS'),r['name']
    print('Lab fits',len(D),'Adult fall surrogates',len(adults))
    print('Median absolute standard fit residual (g, interior scores only)',np.median([abs(r['lab'][1]-(240-r['pts'][9]*100/12)) for r in D if 0<r['pts'][9]<12]))
    for k in ['angularBefore','angularAfter']:
        dif=[r[k][1]-r['pts'][3] for r in adults]
        print(k,'median absolute residual /32',np.median(np.abs(dif)),'within 8 points',sum(abs(v)<=8 for v in dif),'of',len(adults))
    for i in [0,1]:
        ok=0
        for r in D:
            est=np.clip(12*(([140,300][i]-r['check'][i][1])/[20,100][i]),0,12)
            ok+=int(est/2-.051<=r['pts'][[2,5][i]]<=est/2+6.051)
        print('Compatibility of flat median with mixed score', ['low','high'][i],ok,'of',len(D))
    for i in range(8):
        s=[r['sims'][i] for r in adults]
        print(i,'of',192*len(s),'excluded',sum(x['invalid'] for x in s),'large pitch',sum(x['large'] for x in s),'strain>0.8',sum(x['deep'] for x in s))
    for n in ['Skateboard & Scooter','All']:
        A=[r for r in adults if (n=='All' or r['typ']==n) and r['stars']>=4 and not r['flag'] and abs(sum(r['pts'])-r['score'])<.56]
        print(n,len(A))
        for k in [0,1,4,5]:
            for j in [0,1,2]:
                a=min(A,key=lambda r:r['sims'][k]['q'][j][1])
                print(k,j,a['name'],a['sims'][k]['q'][j])
    err=[]
    for m in [.21,.45,.9]:
        for th in [.02,.029]:
            for vn,t,w0 in cases:
                for fl in floors.values():
                    q=base|fl|dict(normal=vn,tangent=t,spin=w0,thickness=th,stress=1.3e6,mass=m,dt=4e-6)
                    x=result(q);y=result(q|dict(dt=1e-6))
                    err.append(abs(x/y-1))
    print('4 vs 1 microsecond, maximum fraction PLA PRA PRV over 36 runs', np.max(err,axis=0)[:3])
    q=base|lab|dict(neck=0,dt=4e-6)
    y=simulate(q)
    assert not y[:,3].any() and min(y[:,8])>=0
    assert abs(trapezoid(y[:,1],y[:,0])-(q['normal']-y[-1,11]))<.01
    assert not simulate(q|dict(normal=0))[:,1:].any()
    assert not simulate(base|dict(friction=0))[:,9].any()
    print('Impulse, symmetry, zero motion and friction checks passed.')
    bench()
if __name__=='__main__':verify_all()
