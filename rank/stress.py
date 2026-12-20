from one import *
import rink
def recover(f,i,j):
    inp=np.load(f'runs/{i:02}.npz')
    d=dict(zip(inp['fields'].tolist(),inp['inputs'][j]))
    q={k:d[k] for k in base}
    v,t,o=cases[2*(f//6)]
    q.update(list(floors.values())[f//3%2])
    q.update(normal=v,tangent=t,spin=o,floorMass=q['floorMass']*d['deckMassFactor'],support=q['support']*d['supportFactor'],floorDamp=q['floorDamp']*d['deckDampFactor'])
    if f%3==1:q['neck']=0
    if f%3==2:q.update(gap=d['delayGap'],bodyK=d['delayK'],bodyC=d['delayC'])
    return q
from scipy.special import expit
def stress(j):
 ans=[]
 for f in [2,8]:
    p=recover(f,45,j)
    for i in range(5):
        q=p.copy()
        if i in [1,4]:q.update(offset=p['offset']*3.33,tangent=p['tangent']+2)
        if i in [2,4]:q.update(bag=.07,thickness=.07,gap=p['gap']-.05,pressure=p['pressure']*.7)
        if i in [3,4]:q.update(inner=.55,travel=.002,friction=.6)
        y=simulate(q,4000)
        l=np.hypot(*filt(y[:,1:3],1650).T)/G
        r=abs(filt(y[:,3],300))
        def cp(L,R):return 100*expit(-10.2+.0433*L+.000873*R-.000000920*L*R)
        ans.append([cp(max(l),max(r)),max(l),max(r),max(y[:,16])/q['bag'],cp(max(l[:1000]),max(r[:1000])),max(y[:,6])/q['pad']])
 return ans
if __name__=='__main__':
 with mp.Pool(5) as pool:z=np.array(pool.map(stress,range(256)))
 np.save('stress.npy',z)
 print(np.c_[z[:,:,0].mean(0),np.percentile(z[:,:,0],95,axis=0),np.median(z[:,:,1:3],0),(z[:,:,3]>.9).mean(0),z[:,:,4].mean(0),z[:,:,5].max(0)].round(3))
