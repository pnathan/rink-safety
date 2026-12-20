"""Retrospective speed-transfer check. Run from repository root."""
import sys,os
from pathlib import Path
here=Path(__file__).resolve().parent
sys.path.insert(0,str(here.parent/'rank'))
os.chdir(here.parent/'rank')
from one import *
import csv
# Approximate rear bars, figures 4-6 of doi:10.1007/s10439-021-02723-0
# g, angular acceleration rad/s^2, speed rad/s
low=np.array([[88,6100,29],[83,5400,27],[57,2050,17]])
test=np.array([[135,8750,38],[130,7050,32],[96,4350,26]])
def run_one(arg):
 i,u=arg
 p=profile(records[25+i],u)
 if i==1:p["travel"]=.010+.005*u[8]
 p.update(solid=1.,neck=1.,floorMass=1e9,friction=.45+.3*u[18],torso=14.3-p['head']-p['mass'],offset=.04*u[17]-.02,gravity=0)
 out=[]
 for v in (4.8,6.2):
    out.append(calc(p|dict(normal=v/2**.5,tangent=v/2**.5,spin=0)))
 return out
def analyze(x):
 with open(here/'transfer.csv','w') as f:
    w=csv.writer(f);w.writerow(['model','metric','low_observed','low_fit','high_observed','q05','median','q95','error_pct','speed_scaling_error_pct','ess'])
    for i,y in enumerate(x):
        good=(y[:,:,3:5]<1).all((1,2))&np.isfinite(y).all((1,2))
        y=y[good]
        weight=softmax(-.5*np.sum(((y[:,0,:3]-low[i])/[10,1000,5])**2,1))
        def q(v):
            idx=v.argsort();a=weight[idx]
            return np.interp([.05,.5,.95],a.cumsum()-a/2,v[idx])
        for j,m in enumerate(['g','rad_s2','rad_s']):
            a=q(y[:,1,j]);t=test[i,j]
            w.writerow([records[i+25]['name'],m,*np.round([low[i,j],q(y[:,0,j])[1],t,*a,100*abs(a[1]/t-1),100*abs(low[i,j]*6.2/4.8/t-1),1/(weight@weight)],2)])
if __name__=='__main__':
 U=qmc.Sobol(19,scramble=True,seed=4893).random_base2(10)
 with mp.Pool(5) as pool:
    x=np.array([pool.map(run_one,[(i,u) for u in U]) for i in range(3)])
 analyze(x)
