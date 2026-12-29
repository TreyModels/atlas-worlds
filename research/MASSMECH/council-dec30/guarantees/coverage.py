"""Inventory of same-year school-law series and source types, before examining directions."""
from collections import defaultdict,Counter
import sys,hashlib,csv,gzip,io,zipfile
from pathlib import Path
source,frame=map(Path,sys.argv[1:])
assert hashlib.sha256(source.read_bytes()).hexdigest()=='cb74bb6a8d81f4aed1a173732545954a1ddd09008dbd55a4a14a4036723b0fea'
assert hashlib.sha256(frame.read_bytes()).hexdigest()=='d86e033ea5b5a36e6328a14777f5a6376f562f03257e76d0997ec6ca7a6e359f'
with gzip.open(frame,'rt') as f:
    codes={r['code'] for r in csv.DictReader(f)}
keep=defaultdict(set)
flags=Counter()
sources=Counter()
with zipfile.ZipFile(source) as z:
    for file in ('SDG_DATA_NATIONAL.csv','SDG_METADATA.csv'):
        with z.open(file) as stream:
            rows=csv.reader(io.TextIOWrapper(stream,encoding='utf-8-sig',newline=''))
            header=next(rows)
            for fields in rows:
                if not fields or not fields[0].startswith('YEARS.FC.') or fields[1] not in codes:
                    continue
                r=dict(zip(header,fields))
                year=int(r['YEAR'])
                if not 1970<=year<=2025: continue
                key='.'.join(fields[0].split('.')[2:])
                if 'TYPE' in r:
                    sources[(key,r['TYPE'],r['METADATA'])]+=1
                    continue
                flags[(key,r['MAGNITUDE'],r['QUALIFIER'])]+=1
                if r['VALUE'] and not (r['MAGNITUDE'] or r['QUALIFIER']):
                    keep[key].add((fields[1],year))
print('Flags',flags)
for name in sorted(keep):
    print(name,'metadata',[(k[1],k[2][:80],n) for k,n in sources.most_common() if k[0]==name][:4])
for stage in ['1T3','02']:
    joint=keep['COMP.'+stage]&keep['FREE.'+stage]
    for s,e in [(1970,1999),(2000,2009),(2010,2019),(2020,2025)]:
        this={(c,y) for c,y in joint if s<=y<=e}
        full={c for c,y in this if all((c,t) in this for t in range(s,e+1))}
        print(stage,s,e,'same years',len(this),'systems',len({c for c,y in this}),'complete systems',len(full))
