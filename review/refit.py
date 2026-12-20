"""Preserve frozen evidence. Regenerate NSW using independent dicts for each resample."""
import os,subprocess,sys
from pathlib import Path
here=Path(__file__).resolve().parent
src=Path(os.environ.get('RINK_SRC',here.parent/'restored')).resolve()/'rank'
dest=here/'refitted'
dest.mkdir(exist_ok=True)
s=(src/'adult.py').read_text()
assert s.count('chosen=[pool[i] for i in pick]')==1
(dest/'adult.py').write_text(s.replace('chosen=[pool[i] for i in pick]','chosen=[pool[i].copy() for i in pick]'))
(dest/'catalog.json').write_bytes((src/'catalog.json').read_bytes())
subprocess.run([sys.executable,'adult.py'],cwd=dest,env=dict(os.environ,PYTHONPATH=str(src),OPENBLAS_NUM_THREADS='1'),check=True)
