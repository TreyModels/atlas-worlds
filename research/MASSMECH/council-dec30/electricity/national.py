"""Extract UN global-reporting country totals from the original JSON with their own Nature codes."""
import csv,sys,json,hashlib
from pathlib import Path
from collections import Counter
from decimal import Decimal
with open('crosswalk.csv') as f:
    mapping={int(r['area']):r['code'] for r in csv.DictReader(f)}
assert len(mapping)==len(set(mapping.values()))==216
data=json.loads(Path(sys.argv[1]).read_bytes())
assert data['totalPages']==1 and len(data['data'])==data['totalElements']
keys=set()
outs=[]
for r in data['data']:
    assert r['series']=='EG_ACS_ELEC' and r['attributes']['Units']=='PERCENT'
    assert r['dimensions']=={'Location':'ALLAREA','Reporting Type':'G'}
    k=int(r['geoAreaCode'])
    y=int(r['timePeriodStart'])
    assert (k,y) not in keys
    keys.add((k,y))
    if k not in mapping or r['value']=='NaN':
        continue
    assert 0<=Decimal(r['value'])<=100 and r['attributes']['Nature'] in {'C','M','E'}
    outs.append([mapping[k],y,r['value'],r['attributes']['Nature'],r['source']])
print('Years and systems',min(r[1] for r in outs),max(r[1] for r in outs),len(set(r[0] for r in outs)))
print(Counter((r[3],r[4]) for r in sorted(outs)))
with open('national.csv','w',newline='') as f:
    w=csv.writer(f,lineterminator='\n')
    w.writerow('code year pct nature source'.split())
    w.writerows(sorted(outs))
print(hashlib.sha256(Path('national.csv').read_bytes()).hexdigest())
