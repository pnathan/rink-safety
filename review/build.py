from pathlib import Path
import csv,json,html
root=Path(__file__).resolve().parent
def data(name):return list(csv.reader((root/name).open()))[1:]
rows=data('audit.csv')
ref={(r[0],r[1]):[r[3],r[6]] for r in data('refit.csv')}
assert len(rows)==1336 and len(ref)==580 and all(len(r)==29 for r in rows)
for r in rows:r.extend(ref.get((r[1],r[4]),[]))
tests='\n'.join((root/s).read_text() for s in ['tests.txt','neck.txt','slip.txt'])
page=(root/'template.html').read_text().replace('/*ROWS*/',json.dumps(rows,separators=(',',':')).replace('</','<\\/')).replace('/*TESTS*/',html.escape(tests))
(root/'Review.html').write_text(page)
