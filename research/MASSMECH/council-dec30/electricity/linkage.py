"""Check the two national series at school reports without transferring a status code."""
import csv
from collections import Counter
from decimal import Decimal
with open('national.csv') as f: un={(r['code'],r['year']):r for r in csv.DictReader(f)}
with open('panel.csv') as f: p=list(csv.DictReader(f))
missing=Counter()
nature=Counter()
diffs=[]
for r in p:
    k=r['code'],r['year']
    if not r['population'] or k not in un:
        missing[k[1]]+=1
        continue
    x=un[k]
    nature[x['nature']]+=1
    if Decimal(x['pct'])!=Decimal(r['population']):
        diffs.append((k[0],k[1],r['stage'],x['pct'],r['population']))
print('Linked school rows by national status',sorted(nature.items()))
print('No comparison by year',sorted(missing.items()))
print('Differences at school rows (system, year, level, UN, WDI)',diffs)
