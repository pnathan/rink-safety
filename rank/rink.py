"""Build and run with python rink.py in this directory. Linux, Python 3.10+."""
import numpy as np, subprocess,csv,ctypes as ct
from scipy.signal import butter,sosfiltfilt
from scipy.optimize import brentq
from scipy.stats import spearmanr
from pathlib import Path
root=Path(__file__).resolve().parent
subprocess.run(['g++','-std=c++17','-O3','-shared','-fPIC',str(root/'mechanics.cpp'),'-o',str(root/'core.so')],check=True)
run=ct.CDLL(str(root/'core.so')).run
run.argtypes=[np.ctypeslib.ndpointer(dtype='float64',flags='C_CONTIGUOUS')]*2+[ct.c_int]*2
run.restype=None
base=dict(dt=2e-6,head=4.45,inertia=.022,mass=.34,thickness=.023,stress=5e5,
 curvature=.105,solid=.88,dense=.60,contact=1e7,damping=450,floorMass=8.,
 support=5e6,floorDamp=2800,friction=.27,offset=.006,inner=.32,travel=.004,
 tether=25000,pad=.005,neck=1.,normal=4.,tangent=2.,spin=-5.,gravity=9.80665,
 radius=.12,recovery=.25,neckK=5000,neckC=286,arm=.075,rot=29.,torso=97.6,bag=0.,pressure=0.,area=0.,beta=0.,loss=0.,mode=0.,gap=1e6,bodyK=0.,bodyC=0.)
columns='time_s normal_ms2 tangent_ms2 pitch_rad_s2 pitch_rad_s center_strain pad_m floor_m surface_N friction_N slip_m head_vn shell_rad_s indentation_m foam_N pitch_rad maxbag_m'.split()
def simulate(p,frames=1250):
    assert p.keys()==base.keys()
    step=round(2e-5/p['dt'])
    assert step>=1 and abs(step*p['dt']-2e-5)<1e-12
    y=np.empty((frames,17))
    run(np.array([p[k] for k in base],float),y,len(y)*step,step)
    return y
def filt(x,hz):
    return sosfiltfilt(butter(2,hz,fs=50000,output='sos'),x,axis=0)
def metrics(p,save=None):
    y=simulate(p)
    lin=np.linalg.norm(filt(y[:,1:3],1650),axis=1)/9.80665
    ang=filt(y[:,3],300)
    if save:
        np.savetxt(save,np.c_[y,lin,ang],delimiter=',',header=','.join(columns+['PLA_g_trace','alpha_filtered']),comments='',fmt='%.9g')
    return dict(PLA_g=max(lin),PRA_rad_s2=max(abs(ang)),PRV_rad_s=max(abs(y[:,4])),
        delta_w=max(abs(y[:,4]-p['spin'])),strain=max(y[:,5]),floor_mm=1000*max(y[:,7]),
        slip_mm=1000*max(abs(y[:,10])),pad_fraction=max(y[:,6])/p['pad'],
        peak_kN=max(y[:,8])/1000,pitch_deg=max(abs(y[:,15]))*180/np.pi)
def write(name,rows):
    with open(name+'.csv','w',newline='') as f:
        w=csv.DictWriter(f,fieldnames=rows[0]);w.writeheader();w.writerows(rows)
lab=dict(torso=1e12,floorMass=19.82,support=0,floorDamp=0,gravity=0,tangent=0,spin=0,offset=0)
data=[('Bont',.260,90.15,1.73,170.40,3.71,7905.05,43.59),
      ('SkateTec010',.293,85.69,2.18,147.54,6.17,6224.81,43.75),
      ('Vitesse',.350,105.52,2.54,170.50,14.49,10859.94,37.70)]
def bench():
    rows=[]
    for name,m,lo,sd,hi,sd2,aa,av in data:
        for H in [.019,.023,.027]:
            p=base|lab|dict(normal=3.8,mass=m,thickness=H)
            fun=lambda S:metrics(p|dict(stress=S))['PLA_g']-lo
            grid=np.geomspace(8e4,2e6,24)
            roots=[brentq(fun,l,h) for l,h in zip(grid[:-1],grid[1:]) if fun(l)<0<fun(h)]
            if not roots:raise ValueError((name,H,min(map(fun,grid))))
            p.update(stress=roots[-1])
            low=metrics(p)
            high=metrics(p|dict(normal=6.2))
            pred=high['PLA_g']
            rows.append(dict(helmet=name,mass_kg=m,H_mm=H*1000,fit_Pa=p['stress'],low_g=lo,low_sd=sd,
                fit_g=low['PLA_g'],high_g=hi,high_sd=sd2,predicted_g=pred,error_pct=100*(pred/hi-1),
                high_strain=high['strain'],observed_PRA=aa,predicted_PRA=high['PRA_rad_s2'],observed_PRV=av,predicted_PRV=high['PRV_rad_s']))
    write('bench',rows)
if __name__=='__main__':
    print(metrics(base));bench()

designs={'skate':{},'skate_slide':dict(inner=.08,tether=4500,travel=.012),
         'vented_bike':dict(mass=.27,solid=.72,thickness=.027,contact=7e6)}
floors={'supported':{},'resilient':dict(floorMass=5.,support=1e6,floorDamp=1100)}
ranges=dict(stress=(.48e6,.95e6),friction=(.10,.50),offset=(-.012,.012),
            spin=(-10,0),dense=(.54,.68),recovery=(.15,.35),pad=(.004,.007),
            neck=(.25,1.25),curvature=(.09,.13))
factors='head inertia thickness contact damping floorMass support floorDamp inner tether'.split()
def study(n=256):
    rng=np.random.default_rng(839)
    draws=[({k:rng.uniform(*v) for k,v in ranges.items()},
            {k:rng.uniform(.8,1.2) for k in factors}) for _ in range(n)]
    rows=[];summary=[];sens=[]
    for model,dp in designs.items():
      for floor,fp in floors.items():
       for speed in [3.,4.,5.]:
        case=dict(design=model,floor=floor,speed=speed)
        p=base|dp|fp|dict(normal=speed)
        nom=metrics(p,'trace_'+model+'_'+floor+'.csv' if speed==4 else None)
        group=[]
        for i,(vals,mults) in enumerate(draws):
            q=p|vals|{k:p[k]*v for k,v in mults.items()}
            y=metrics(q)
            group.append(case|dict(draw=i)|q|y)
        rows.extend(group)
        for k in nom:
            v=[r[k] for r in group]
            l,med,h=np.percentile(v,[5,50,95])
            summary.append(case|dict(metric=k,nominal=nom[k],p05=l,median=med,p95=h))
            if k in ['PLA_g','PRA_rad_s2','PRV_rad_s']:
                for key in list(ranges)+factors:
                    sens.append(case|dict(metric=k,input=key,rho=spearmanr(v,[r[key] for r in group]).statistic))
    write('samples',rows);write('summary',summary);write('sensitivity',sens)
def verify():
    checks=[]
    for d in designs.values():
      for f in floors.values():
       for v in [3.,4.,5.]:
        p=base|d|f|dict(normal=v)
        a=metrics(p);b=metrics(p|dict(dt=1e-6))
        checks.append({k:abs(a[k]/b[k]-1) for k in list(a)[:4]})
    print('max relative time-step differences', {k:max(r[k] for r in checks) for k in checks[0]})
    assert max(max(r.values()) for r in checks)<.02
    p=base|lab|dict(neck=0)
    y=simulate(p)
    assert not y[:,3].any() and min(y[:,8])>=0
    from scipy.integrate import trapezoid
    assert abs(trapezoid(y[:,1],y[:,0])-(p["normal"]-y[-1,11]))<.01
    assert not simulate(p|dict(normal=0))[:,1:].any()
    assert not simulate(base|dict(friction=0))[:,9].any()
if __name__=='__main__':
    verify();study()
