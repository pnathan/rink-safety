from one import *
def draw(arg):
 horse,u=arg
 p=profile(dict(kind='spec',group='Bike',mass=0,slip=u[12]<.5),u)
 p.update(mass=1.5,dt=2e-6,thickness=.023+.032*u[1],radius=.135,curvature=.105+.045*u[10],inner=.16+.32*u[7],travel=.002+.004*u[8],tether=14000+21000*u[9])
 q=p|dict(neck=0,head=4.7,floorMass=1e9,support=0,floorDamp=0,tangent=0,spin=0,offset=0,gravity=0)
 vv=[6.,9.5]
 a=calc(q|dict(normal=vv[0]))
 b= calc(q|dict(normal=vv[1]))
 c=a
 m=4.1+u[19]
 p.update(head=m,torso=M-m,inertia=.018+.009*u[20],offset=.024*u[21]-.012,neck=.25+u[22],friction=.1+.4*u[23],stress=p['stress']*(.78+.44*u[24]),gap=.02+.06*u[25],bodyK=140000+260000*u[26],bodyC=1400+2200*u[27])
 res=[]
 for v,t,o in cases[::2]:
    for f in floors.values():
        r=p|f|dict(normal=v,tangent=t,spin=o)
        for j,k in enumerate(['floorMass','support','floorDamp']):r[k]*=.8+.4*u[28+j]
        res.append(calc(r))
 return np.array([a,b,c]+res)
if __name__=='__main__':
 U=qmc.Sobol(31,scramble=True,seed=18).random_base2(10)
 with mp.Pool(6) as pool:
    for h in (2,):
        x=pool.map(draw,[(h,u) for u in U])
        np.savez_compressed(str(h),x=x,u=U)
