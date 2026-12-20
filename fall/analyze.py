from pathlib import Path
import pandas as pd,numpy as np
root=Path(__file__).parent
d=pd.read_csv(root/'main.csv')
print(d.groupby(['surface','twist','active'])[['hit','shoulder_lead','back_lead','pelvis_lead','down_ms','horizontal_ms','torso_deg','force_kN','g','alpha','dw10','lag','coronal','sagittal','axial','lag_pre','peak_lag_ms','neck_max_deg']].median().round(2).to_string())
print(d.groupby(['surface','twist','active']).first if False else d.groupby(['surface','twist','active','first']).hit.agg(['count','sum']).to_string())
print(d[['neck_max_deg','g','lag','alpha','floor_mm']].max())
for s in range(3):
 a,b=[d[(d.surface==s)&(d.active==0)&(d.twist==t)] for t in [0,1]]
 print(s,'slower yet higher lag',sum((b.down_ms.values<a.down_ms.values)&(b.lag.values>a.lag.values)), 'higher alpha',(b.alpha.values>a.alpha.values).sum(),'higher lag',(b.lag.values>a.lag.values).sum())
if (root/'checks.csv').exists():
 c=pd.read_csv(root/'checks.csv')
 for k,u in c.groupby(['us','softness','twist']):
  x=d.merge(u.assign(twist=abs(u.twist)),on=['surface','draw','twist','active'])
  print(k,*[np.percentile(abs(x[t+'_y']/x[t+'_x']-1),[50,95]).round(3) for t in ['down_ms','g','alpha','lag']])
