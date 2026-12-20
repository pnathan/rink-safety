from replay import *
def valid(y):return (y[...,3]<1)&(y[...,4]<1)&(y[...,5]<1)&np.isfinite(y).all(-1)
weights=[]
for h,n,g,b in json.load(open(src/'lab.json')):
 x=np.load(src/(str(h)+'.npz'))['x'];ok=valid(x)
 w=sum(np.exp(-.5*(((x[:,k,0]-np.mean(g))/18)**2+((x[:,2,0]-b[0])/24)**2+((x[:,2,1]/1000-b[1])/2.5)**2))*ok[:,k]*ok[:,2] for k in ([0] if h else [0,1]))
 weights.append(w)
x=np.load(src/'2.npz')['x']
for n,l,t in [('Shoei Z-One',166,263),('Arai GP5 RC',177,281),('PHPS',184,279),('TRL membrane prototype',170,244)]:
 w=np.exp(-.5*(((x[:,0,0]-l)/15)**2+((x[:,1,0]-t)/25)**2))*valid(x[:,:2]).all(1)
 weights.append(w)
lab={'150 VTX / Poron':[92,7460],'150 VN':[94,6460],'150 3D':[109,8350],'85':[94,7270],'65':[105,6830]}
b=np.load(src/'bench.npy')
for n,v in lab.items():
 e=np.log(b/np.median(b,axis=0))-np.log(v/np.median(list(lab.values()),axis=0))
 weights.append(np.exp(-.5*((e/.2)**2).sum(1)))
items=[]
for i,(n,c,_,url,z) in enumerate(json.loads((src/'results.json').read_text())):
 key='o'+str(i) if i<60 else 'c0' if i<72 else 'c1' if i<87 else 'm2' if i<91 else 'b' if i<96 else 'a'+url.split('/')[-1]
 items.append((key,n,c,z))
for r in json.loads((root/'atlas/new.json').read_text()):
 if 'sim'in r:items.append(('n'+str(r['batch']),r['name'],r['sport']+' proxy',r['sim']))
for i,r in enumerate(json.loads((root/'atlas/reference.json').read_text())['batches']):
 items.append(('v'+str(i),str(r['signature']),'VT family',r['sim']))
assert len(items)==334 and len(weights)==36
def quant(v,w,legacy=False):
 if not legacy:v,w=v[w>0],w[w>0]
 i=v.argsort();u=w[i]/w.sum()
 return np.interp([.05,.5,.95],u.cumsum()-(u[i] if legacy else u)/2,v[i])
rows=[];fixed={};errors=[]
for i,(key,name,c,z) in enumerate(items):
 data=np.load(out/(key+'.npy'))
 w=weights[i-60] if 60<=i<96 else np.ones(len(data))
 fixed[str(i)]=[]
 for j,y in enumerate(data.transpose(1,0,2)):
  a=w*(1-y[:,13])
  def avg(v):return round(100*np.average(v,weights=a),2)
  def q(t,old=False):
   return quant(y[:,t],a,old) if i<241 else np.percentile(y[a>0,t],[5,50,95])
  target=np.array(z[j][3:5] if i<241 else z[j][:2])
  diff=abs(np.array([q(t,True) for t in [0,1]])-target)
  if diff.max()>.006:errors.append((i,key,j,diff.max().round(3)))
  fixed[str(i)].append([q(t).round(3).tolist() for t in [0,1]])
  rows.append([i,key,name,c,j,*[v for t in [0,1,5] for v in q(t).round(3)],*[q(t)[1].round(3) for t in [2,3,4,6,7,8]],avg(y[:,8]<4),avg(y[:,10]),avg(y[:,11]),avg(y[:,12]),round(100*np.average(y[:,13],weights=w),3),round(a.sum()**2/(a@a),1),avg(y[:,14]>30),round(q(0)[1]-target[0,1],3),avg(y[:,6]>=(frames(key)*.02-1))])
print(len(errors),errors[:12])
with open(here/'audit.csv','w') as f:
 writer=csv.writer(f);writer.writerow('id key name evidence case g05 g50 g95 alpha05 alpha50 alpha95 lag05 lag50 lag95 contact_kN head_kN torque_Nm lag_ms lag20_deg width_ms short_pct stop_pct large_pct late_pct excluded_pct ESS earlyLarge_pct deltaG boundary_pct'.split());writer.writerows(rows)
(here/'corrected.json').write_text(json.dumps({str(i):fixed[str(i)] for i in range(241)}))
assert not errors,errors[:5]
assert np.allclose(quant(np.array([2,1,3]),np.array([8,1,1])),[1,2,3])
