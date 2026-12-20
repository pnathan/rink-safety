from rink import *
from scipy.optimize import least_squares
def residual(x):
    r=[]
    for (_,m,g,*_),aa,w in zip(data,[3033.54,2651.95,6089.09],[29.19,25.08,24.02]):
        y=metrics(base|lab|dict(mass=m,normal=3.8,stress=g*g*85,neckK=x[0]*1000,neckC=x[1],rot=x[2]))
        r.extend([y['PRA_rad_s2']/aa-1,y['PRV_rad_s']/w-1])
    return r
print(least_squares(residual,[35,160,25],bounds=([5,20,10],[100,400,200]),diff_step=.001).x)
