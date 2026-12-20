import json,glob
for fn in sorted(glob.glob('runs/*.json')):
 a=json.load(open(fn));print(fn,a['name'],a['ess'],[round(x[1])for x in a['fit']],[(round(b['q'][0][1]) if b['q'] else None,b['invalid'],b['stop'],b['late']) for b in [a['sims'][i] for i in (0,1,4,5)]])
