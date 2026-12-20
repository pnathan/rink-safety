import re,html,json,collections
rows=[]
for link in open('urls'):
 slug=link.strip().split('/')[-1]
 try:
    raw=open('cached/'+slug).read()
    t=' '.join(html.unescape(re.sub('<[^>]*>',' ',raw.split('<main')[-1].split('</main>')[0])).split()).split(';"> ')[-1].split('Other safe choices')[0]
    name,year,age,typ,score,stars=re.search(r'^(.*?) Tested in (\d+) (\w+) (.*?) Score ([\d.]+) out of 100 Star rating (\d)',t).groups()
    scores=[float(x) for x in re.findall(r'([\d.]+) / \d+',t)]
    assert len(scores)==12
    specs=t.split('Helmet Type ')[1]
    mass=float(re.search(r'Weight.*?([\d.]+)\s*g',specs).group(1))
    shell=specs.split('material ')[1].split(' AIMS')[0] if 'material ' in specs else 'Unlisted'
    aim=re.search(r' AIMS (.*?) Retention',specs).group(1)
    rows.append(dict(name=name,year=year,age=age,typ=typ,score=float(score),stars=int(stars),pts=scores[:11],mass=mass,shell=shell,aim=aim.replace('YES AIMS Type ',''),url=link.strip(),flag='Modifier' in t))
 except Exception as e:
    if __import__('os').path.exists('cached/'+slug):print(slug,str(e),t[:120],t[-220:])
print(len(rows),collections.Counter((r['age'],r['typ']) for r in rows))
json.dump(rows,open('nsw/catalog.json','w'))
