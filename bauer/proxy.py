from study import *
def bench(i):
    return calc(recover(2,32,i)|dict(normal=3.8,tangent=0,spin=0,offset=.025,head=4.5,inertia=.022,thickness=.022,neck=0,floorMass=1e8,floorDamp=0,support=0,friction=.35,gravity=0))[:2]
if __name__=='__main__':
    with mp.Pool(4) as pool:b=np.array(pool.map(bench,range(256)))
    print(np.percentile(b,[5,50,95],axis=0))
    np.save('bench.npy',b)
