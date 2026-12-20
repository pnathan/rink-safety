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
def longer(pair):
 i,j=pair
 out=[]
 for f in [2,5,8,11]:
    q=recover(f,i,j)
    y=simulate(q,4000)
    lin=np.hypot(*filt(y[:,1:3],1650).T)/G
    alpha=filt(y[:,3],300)
    out.append([max(lin),max(abs(alpha)),max(abs(y[:,4])),max(y[:,5]),max(y[:,6])/q['pad'],y[-1,16]/q['bag'],max(abs(y[:,15]))*180/np.pi,max(y[:,8])/1000,np.sum(y[:,8]>100)*.02,y[-1,8]>100,np.argmax(lin)*.02])
 return out
if __name__=='__main__':
 with mp.Pool(5) as pool:
    for i in (44,45,46,47,56):
        a=pool.map(longer,[(i,j) for j in range(256)])
        np.save('long%d.npy'%i,a)
