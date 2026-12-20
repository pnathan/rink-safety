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
def check():
    import ctypes as ct
    subprocess.run(['g++','-O3','-fPIC','-shared','soft.cpp','-o','soft.so'],check=True)
    alt=ct.CDLL(str(Path('soft.so').resolve())).run
    alt.argtypes=rink.run.argtypes;alt.restype=None
    original=rink.run
    rows=[];difference=[]
    for i in [6,26,27,29,44,45,46,47,48,49,53,54,55,56,57,58,59]:
      d=np.load(f'runs/{i:02}.npz'); xx=d['results']
      for f in (2,8):
        x=xx[f];y=[]
        for j in range(256):
            p=recover(f,i,j)
            if j%32==0:
                a=calc(p)
                assert np.allclose(x[j],a)
                b=calc(p|dict(dt=2e-6))
                difference.append(abs(a[:3]-b[:3])/np.maximum(1,b[:3]))
            rink.run=alt;y.append(calc(p));rink.run=original
        y=np.array(y)
        median=lambda x:float(np.median(x[:,0]))
        rows.append(dict(name=records[i]['name'],case=f,base_g=median(x),soft_g=median(y),base_outside=int(sum((x[:,3:6]>=1).any(axis=1))),soft_outside=int(sum((y[:,3:6]>=1).any(axis=1)))))
    write('endstop',rows)
    print('Numerical check on',len(difference),'draws; median and maximum relative changes, g, pitch acceleration and pitch speed',np.median(difference,axis=0),np.max(difference,axis=0))
    p=base|dict(neck=0,normal=5.82,gravity=0,spin=0,tangent=0,offset=0)
    for u in [p,p|dict(mode=1,bag=.12,thickness=.12,area=.025,beta=.5,loss=.6,pressure=72000),p|dict(mode=2,bag=.07,area=.025,beta=.5,loss=.6,pressure=55000)]:
        y=simulate(u,2000)
        assert min(y[:,8])>=0 and max(abs(y[:,3]))==0
        assert not simulate(u|dict(normal=0))[:,1:].any()
        print('Impulse check, mode',u['mode'],'velocity error',abs(trapezoid(y[:,1],y[:,0])-(u['normal']-y[-1,11])))
if __name__=='__main__':check()
