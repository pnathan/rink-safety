from catalog import records
import numpy as np,json
from scipy.special import expit
D=[]
def valid(y):return (y[...,3]<1)&(y[...,4]<1)&(y[...,5]<1)&np.isfinite(y).all(-1)
def quant(v,w):
 i=v.argsort();u=w[i]/w.sum()
 return np.interp([.05,.5,.95],u.cumsum()-u[i]/2,v[i]).round(3).tolist()
def add(name,group,note,src,x,w=None):
 if w is None:w=np.ones(len(x))
 result=[]
 for y in x.transpose(1,0,2):
    a=w*valid(y)
    if a.sum()==0:result.append(None);continue
    l,r=y[:,:2].T
    p=100*expit(-10.2+.0433*l+.000873*r-.000000920*l*r)
    def avg(v,z=a):return round(np.average(v,weights=z),3)
    result.append([avg(p),quant(p,a),avg(100.*(p<5)),quant(l,a),quant(r,a),avg(100.*(~valid(y)),w),avg(100.*((y[:,5]>=.9)|(y[:,3]>=.84)),w),round(a.sum()**2/(a@a)),avg(100.*(y[:,6]>30)),avg(100.*(y[:,9]>0))])
 D.append([name,group,note,src,result])
for i,r in enumerate(records):
 v=np.load('runs/%02d.npz'%i)['results'][[2,5,8,11]].transpose(1,0,2)
 if i in (44,45,46,47,56):v=np.load('long%d.npy'%i)
 cat='Concept' if i in (45,46,47,48,53,54,55) else 'Inflated only' if i==44 else 'Architecture' if not r['test'] else 'Rear oblique' if i in (25,26,27,56,57,58,59) else 'Rear ram' if i in (28,29,30) else 'Other sites'
 add(r['name'],cat,r['group']+' · '+r['note']+(' Nominal mass %d g.'%r['mass'] if r['mass'] else '')+(' Lab inputs '+str(r['test']) if r['test'] else ''),r['source'],v)
for h,n,g,b in json.load(open('lab.json')):
 x=np.load(str(h)+'.npz')['x'];ok=valid(x)
 w=sum(np.exp(-.5*(((x[:,k,0]-np.mean(g))/18)**2+((x[:,2,0]-b[0])/24)**2+((x[:,2,1]/1000-b[1])/2.5)**2))*ok[:,k]*ok[:,2] for k in ([0] if h else [0,1]))
 add(n,'Other sites',('Riding · 6 m/s' if h else 'Cycling · mixed 4.70 and 5.42 m/s')+' · straight g '+str(g)+' · angled B [g, krad/s², rad/s] '+str(b)+' · speed held out','https://s7g10.scene7.com/is/content/folksam/'+('S4977_4168pdf' if h else 'S40150_4544pdf'),x[:,3:],w)
x=np.load('2.npz')['x']
for n,l,t in [('Shoei Z-One',166,263),('Arai GP5 RC',177,281),('PHPS',184,279),('TRL membrane prototype',170,244)]:
 w=np.exp(-.5*(((x[:,0,0]-l)/15)**2+((x[:,1,0]-t)/25)**2))*valid(x[:,:2]).all(1)
 fit=[quant(x[:,i,0],w)[1] for i in range(2)]
 add(n,'Rear flat','Historical TRL · medium ~1.5 kg · measured rear g at 6 and 9.5 m/s '+str([l,t])+', fitted medians '+str(fit)+'. No angular fit.','https://sharp.dft.gov.uk/wp-content/themes/sharp2017/pdfs/Motorcyclists-Hemets-and-Visors-Test-Methods-and-New-Technologies-Final-Report.pdf',x[:,3:],w)
lab={'150 VTX / Poron':[92,7460],'150 VN':[94,6460],'150 3D':[109,8350],'85':[94,7270],'65':[105,6830]}
b=np.load('bench.npy')
for n,v in lab.items():
 e=np.log(b/np.median(b,axis=0))-np.log(v/np.median(list(lab.values()),axis=0))
 add('Bauer RE-AKT '+n,'Hockey transfer','NHL/NHLPA approximate multi-site [g, rad/s²] '+str(v)+' · 22 mm assumed liner.','https://ubortho.com/wp-content/uploads/2023/06/NHL_PlayerHelmetTest_Poster.pdf',np.load('sweep.npy')[[0,2,1,3],1].transpose(1,0,2),np.exp(-.5*((e/.2)**2).sum(1)))
for r in json.load(open('catalog.json')):
 if r['age']=='Adult':
    slug=r['url'].split('/')[-1]
    v=np.load('adults/'+slug+'.npz')['x']
    add(r['name'],'NSW skate' if r['typ'].startswith('Skate') else 'NSW other',str(r['year'])+' · '+r['typ']+' · '+str(r['mass'])+' g · '+str(r['shell'])+' · '+str(r['aim'])+' · score inputs '+str(r['pts']),r['url'],v)
assert len(D)==241
json.dump(D,open('results.json','w'),allow_nan=False)
