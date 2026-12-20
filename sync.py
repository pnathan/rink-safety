from pathlib import Path
import time,shutil
for _ in range(175):
 for path in Path('pages').iterdir():
    if path.stat().st_size>90000 and '</html>' in path.read_text():
        target=Path('cached')/path.name
        if not target.exists() or target.stat().st_size<90000:shutil.copy(path,target)
 n=sum(p.stat().st_size>900 for p in Path('cached').iterdir())
 if n==168:break
 time.sleep(2)
print('Cached',n)
