import csv,json,numpy as np
from pathlib import Path
from catalog import records
D=[]
soft=list(csv.DictReader(open('endstop.csv')))
output=[]
for i,rec in enumerate(records):
 r=json.load(open(f'runs/{i:02}.json'))
 assert all(r[k]==v for k,v in rec.items())
 d=np.load(f'runs/{i:02}.npz')
 for j,s in enumerate(r['sims']):
    x=d['results'][j]
    assert np.isfinite(x).all()
    ok=(x[:,3:6]<1).all(1)
    assert sum(~ok)==s['invalid']
    assert abs(np.median(x[ok,0])-s['q'][0][1])<.001
    severe=(x[:,5]>=.9) if rec['group']=='Pre-inflated' or i in (44,45) else (x[:,3]>=.84)
    s['severe']=int(sum(severe))
    s['split']=[round(float(np.median(x[ok&b,0])),1) if sum(ok&b)>4 else None for b in [~severe,severe]]
    s['soft']=next((a for a in soft if a['name']==r['name'] and int(a['case'])==j),None)
    row=dict(helmet=r['name'],category=r['group'],test_type=r['kind'],speed=[5.8203,6.5975][j//6],floor=['stiff','resilient'][j//3%2],body=['unsupported','isolated','delayed'][j%3],n=256,excluded=s['invalid'],severe= s['severe'],air_stop=s['stop'],pitch_gt30=s['large'],loaded_at_end=s['late'],source=r['source'])
    for key,vals in zip(['peak_g','pitch_rad_s2','pitch_rad_s','compression','pad_fraction','air_fraction','pitch_deg','raw_deck_kN','time_above100N_ms','end_loaded_bool','time_to_peak_ms'],s['q']):
        for suffix,v in zip(['p05','median','p95'],vals):row[key+'_'+suffix]=v
    output.append(row)
 D.append(r)
with open('scenarios.csv','w') as f:
 w=csv.DictWriter(f,fieldnames=output[0]);w.writeheader();w.writerows(output)
Path('Single-impact.html').write_text(Path('page.html').read_text().replace('RECORDS_HERE',json.dumps(D,ensure_ascii=False).replace('</','<\\/')))
print('products and concepts',len(D),'scenarios',len(output),'runs',len(output)*256)
