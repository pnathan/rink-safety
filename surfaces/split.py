from pathlib import Path
root=Path(__file__).resolve().parent
r=(root/'results.csv').read_text().splitlines()
assert len(r)==8065
for i,name in enumerate(['hard','foam']):
 (root/(name+'.csv')).write_text('\n'.join([r[0]]+r[1+i*4032:1+(i+1)*4032])+'\n')
