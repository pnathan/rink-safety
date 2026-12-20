from replay import *
print('key,valid_common,base_g,base_lag_deg,median_paired_ratios_[g lag pitch_accel]_for_neck50_neck150_gapInfinity')
for key in ['o6','apoc-octal-mips','as1-lifer','o32','o45','o57','aspecialized-align-ii-mips']:
 r=[]
 for i in range(0,size(key),4):
  p=recover(key,i)[2]
  v=np.array([response(p|d,frames(key)) for d in [{},{'neck':.5*p['neck']},{'neck':1.5*p['neck']},{'gap':1e6}]])
  if v[:,13].any():continue
  u=v[:,[0,5,1]]
  r.append(np.r_[u[0,:2],(u[1:]/u[0]).flatten()])
 print(key,len(r),*np.median(r,axis=0).round(3))
