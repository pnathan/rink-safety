"""Reference ensembles separate from named models. Ignore STAR outcomes entirely."""
import os
from sim import root,np,draw,qmc,multiprocessing,continuous,family,json,summary
# Each vector is [mass_min, mass_max, thickness_min, thickness_max, stress_min,
# stress_max, recovery_min, recovery_max] in g, mm, MPa and dimensionless units.
family.update(cycle=[220,450,18,32,.28,2.45,.15,.35],ice=[420,700,14,30,.25,1.55,.42,.82],winter=[350,670,18,32,.28,2.45,.15,.35])
groups={'bicycle':'cycle','hockey':'ice','snowsport':'winter','equestrian':'riding','whitewater':'water','varsity-football':'grid'}
def signature(s,r):
 name=r[0].lower()
 if 'soft-shell' in name or 'anti ordinary' in name:return None
 # Deliberately ignore all scores and names except explicit slip designators.
 return (groups[s],round(r[4]*453.59237) if s=='varsity-football' else 0,'mips' in name,False)
if __name__=='__main__':
 continuous()
 V=json.loads((root/'virginia.json').read_text())
 keys=list(dict.fromkeys(signature(s,r) for s,rows in V.items() for r in rows if signature(s,r)))
 U=qmc.Sobol(31,scramble=True,seed=2091).random_base2(8)
 out={}
 with multiprocessing.get_context('fork').Pool(min(6,os.cpu_count() or 1)) as pool:
    for k in keys:
        x=np.array(pool.map(draw,[(k,u) for u in U],chunksize=8))
        assert np.isfinite(x).all()
        out[k]=summary(x)['sim']
 result={'families':family,'batches':[dict(signature=k,sim=v) for k,v in out.items()],
 'map':{s:[keys.index(signature(s,r)) if signature(s,r) else None for r in rows] for s,rows in V.items()}}
 (root/'reference.json').write_text(json.dumps(result))
 print(len(keys))
