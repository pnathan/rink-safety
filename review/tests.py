from replay import *
t=np.arange(4000)*dt
I,k,c=params[1];b=c/(2*I);w=np.sqrt(k/I-b*b)
exact=-4000*I/k*(1-np.exp(-b*t)*(np.cos(w*t)+b/w*np.sin(w*t)))
err=max(abs(angle(np.full(len(t),4000.))-exact))
assert err<1e-6 and not angle(t*0).any()
print('step error rad',err)
for d in [.002,.006,.012]:
 x=4000*np.sin(np.pi*t/d)*(t<d)
 assert np.allclose(angle(-2*x),-2*angle(x))
 print('half sine ms, peak lag deg, with reversed second pulse',d*1000,*[np.degrees(max(abs(angle(u)))) for u in [x,x-np.roll(x,round(d/dt))]])
print('key n | paired median ratios vs base: g(dt1us) lag(dt1us) g300 g1000 lag80ms lag20ms lagNoNeck lagK70 lagK130 lagXYZ alpha1000 lag1000')
for key in ['o6','apoc-octal-mips','as1-lifer','o32','o45','o57','aspecialized-align-ii-mips']:
 rows=[]
 for i in range(0,size(key),8):
  for p in recover(key,i)[::2]:
   y,a,x,l=response(p,4000,True)
   if max(y[:,5])>=1 or max(y[:,6])>=p['pad'] or (p['mode'] and max(y[:,16])>=p['bag']):continue
   n=frames(key);_,aa,_,ll=response(p|dict(dt=1e-6),n,True)
   h=max(abs(l[:n]));g=max(a[:n])
   def peak(v):return max(abs(v[:n]))/h
   def ga(f):return max(np.hypot(*filter_signal(y[:n,1:3],f).T))/g
   def ang(**kw):return np.degrees(angle(x,**kw))
   hi=filter_signal(y[:n,3],1000)
   rows.append([max(aa)/g,peak(ll),ga(300),ga(1000),max(abs(l))/h,peak(l[:1000]),peak(response(p|dict(neck=0.),n,True)[3]),peak(ang(stiff=.7)),peak(ang(stiff=1.3)),peak(np.sqrt(l*l+.25*(ang(axis=0)**2+ang(axis=2)**2))),max(abs(hi))/max(abs(x[:n])),peak(np.degrees(angle(hi)))])
 print(key,len(rows),*np.median(rows,axis=0).round(4),flush=True)
 print('95th absolute fractional step change',*np.percentile(abs(np.array(rows)[:,:2]-1),95,axis=0))
