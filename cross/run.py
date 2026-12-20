from one import *
def draw(arg):
 horse,u=arg
 p=profile(dict(kind='spec',group='Bike',mass=0,slip=u[12]<.5),u)
 if horse:p.update(mass=.35+.35*u[0],thickness=.018+.020*u[1])
 q=p|dict(neck=0,head=4.7,floorMass=1e9,support=0,floorDamp=0,tangent=0,spin=0,offset=0,gravity=0)
 vv=[6.,6.] if horse else [4.7,5.42]
 a=calc(q|dict(normal=vv[0]))
 b=a if horse else calc(q|dict(normal=vv[1]))
 c=calc(q|dict(normal=6.25/2**.5,tangent=6.25/2**.5,offset=.04*u[17]-.02,friction=.45+.30*u[18]))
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
    for h in (0,1):
        x=pool.map(draw,[(h,u) for u in U])
        np.savez_compressed(str(h),x=x,u=U)
