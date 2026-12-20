import numpy as np,json,csv
from pathlib import Path
d=json.load(open('results.json'))
z=np.load('stress.npy')[:,:,0].mean(0)
t=''.join(f'<tr><td>{n}<td>{z[i]:.2f}%<td>{z[i+5]:.2f}%</tr>' for i,n in enumerate(['Full depth','Glide + offset','Reduced depth and pressure','High coupling','Combined']))
Path('Helmet-screen.html').write_text(Path('template').read_text().replace('STRESSHERE',t).replace('DATAHERE',json.dumps(d).replace('</','<\\/')))
with open('screen.csv','w') as f:
 w=csv.writer(f)
 w.writerow('name evidence inputs source fall deck mean_proxy_pct p05_pct median_pct p95_pct below5_share_pct g05 g50 g95 pitch05 pitch50 pitch95 excluded_pct stop_pct ESS large_angle_pct late_load_pct'.split())
 for n,c,note,u,r in d:
    for j,a in enumerate(r):w.writerow([n,c,note,u,['drop','pivot'][j//2],['stiff','resilient'][j%2],a[0],*a[1],a[2],*a[3],*a[4],*a[5:]])
