from pathlib import Path
import json,csv,collections
D=[json.load(open('runs/'+r['url'].split('/')[-1]+'.json')) for r in json.load(open('catalog.json'))]
assert len(set(r['url'] for r in D))==len(D)
assert all(len(r['pts'])==11 and all(0<=x<=m for x,m in zip(r['pts'],[6,6,12,32,8,12,2,2,6,12,2])) for r in D)
print(len(D),collections.Counter(r['age'] for r in D),collections.Counter(r['year'] for r in D))
Path('Rink-Explorer.html').write_text(Path('template.html').read_text().replace('DATAHERE',json.dumps(D).replace('</','<\\/')))
with open('results.csv','w') as f:
 w=csv.writer(f);w.writerow(['name','year','age','category','NSW_total','stars','modifier','mass_g','coverage','retention','low','angular','point_load','high','high_var','low_var','stability','standard','standard_var','scenario','deck','invalid','crush_over_80pct','pitch_over_30deg']+[k+'_'+u for k in ['g','pitch_rad_s2','pitch_rad_s','strain','pad_fraction','pitch_deg','deck_kN','head_normal_net_kN','time_over_100N_ms','head_net_kN','impulse_Ns'] for u in ['p05','median','p95']]+['source'])
 for r in D:
    for i,s in enumerate(r.get('sims',[{}])):
        w.writerow([r[k] for k in ['name','year','age','typ','score','stars','flag','mass']]+r['pts']+([['drop','glide','pivot','isolated'][i//2],['supported','resilient'][i%2],s['invalid'],s['deep'],s['large']]+sum(s['q'],[]) if s else ['lab_only']+['']*37)+[r['url']])
