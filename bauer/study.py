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
def task(i):
    return [[calc(recover(f,32,i)|dict(thickness=h/1000)) for h in (16,22,28)] for f in (2,8,5,11)]
if __name__=='__main__':
    with mp.Pool(5) as pool:x=np.array(pool.map(task,range(256))).transpose(1,2,0,3)
    np.save('sweep.npy',x)
    for a in x:
        for b in a:
            ok=(b[:,3]<1)&(b[:,4]<1)&np.isfinite(b).all(axis=1)
            print(ok.sum(),np.percentile(b[ok,0],[5,50,95]).round(),np.median(b[ok,1]).round(),sum(b[:,3]>.8))
