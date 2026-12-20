import csv
import matplotlib.pyplot as plt
import numpy as np
rows=list(csv.DictReader(open('summary.csv')))
fig,axes=plt.subplots(1,3,figsize=(12,5))
fig.subplots_adjust(left=.07,right=.98,top=.76,bottom=.25,wspace=.26)
fig.text(.06,.91,'Rear impact on hardwood   /   Generic skate helmet',fontsize=18,weight='bold')
fig.text(.06,.84,'Median and 5th–95th percentiles of 256 assumed input combinations per point',fontsize=12)
for ax,(metric,title) in zip(axes,[('PLA_g','Linear acceleration (g)'),('PRA_rad_s2','Pitch acceleration (rad/s²)'),('PRV_rad_s','Pitch speed (rad/s)')]):
    for floor,color,dx in [('supported','#165682',-.06),('resilient','#ac490c',.06)]:
        a=np.array([[float(r[k]) for k in ['speed','p05','median','p95']] for r in rows if r['design']=='skate' and r['floor']==floor and r['metric']==metric])
        x,l,m,h=a.T
        ax.errorbar(x+dx,m,[m-l,h-m],color=color,fmt='o',capsize=5,label=floor.capitalize())
    ax.set(title=title,xticks=[3,4,5],xlabel='Normal speed (m/s)',ylim=(0,None),xlim=(2.6,5.4))
    ax.grid(axis='y',alpha=.2);ax.spines[['right','top']].set_visible(False)
axes[0].legend(frameon=False,fontsize=9)
fig.text(.06,.075,'Tangential speed held at 2 m/s. Floor properties are assumed. Bands exclude model bias and do not estimate concussion risk.',fontsize=10)
fig.savefig('Rink-impact.png',dpi=150)
