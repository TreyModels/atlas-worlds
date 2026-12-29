"""National date and source coverage. No movements measured. Arguments OPRI.zip and optional WDI births JSON. Defaults to archived dates."""
import csv,io,json,hashlib,sys
from collections import defaultdict
from pathlib import Path
from decimal import Decimal
from zipfile import ZipFile
root=Path(__file__).resolve().parent
archive=Path(sys.argv[1])
assert hashlib.sha256(archive.read_bytes()).hexdigest()=='eac7b6f4ae6544974337d65e444330508b44ce94885b74364e59787be659bdac'
codes=set((Path(__file__).resolve().parent.parent/'guarantees/systems.txt').read_text().split())
dates=defaultdict(list)
if len(sys.argv)>2:
    wdi=Path(sys.argv[2])
    assert hashlib.sha256(wdi.read_bytes()).hexdigest()=='2eb19550cfa88b02104aecbf20679239b0d77e90919e35b102289ae4ba600467'
    for r in json.loads(wdi.read_bytes())[1]:
        if r['countryiso3code'] in codes and r['value'] is not None:dates[r['countryiso3code']].append(int(r['date']))
else:
    path=root/'dates.csv'
    assert hashlib.sha256(path.read_bytes()).hexdigest()=='5ab2b94fba3aa97e1d00bdd4dd4fa9bcdb66975d10de82be118ce68643a5cedf'
    with path.open() as f:
        for r in csv.DictReader(f):
            if r['WDI']=='SP.REG.BRTH.ZS' and r['code'] in codes:dates[r['code']].append(int(r['year']))
pairs=[]
for c,ys in sorted(dates.items()):
    ys.sort()
    for a,b in zip(ys,ys[1:]):
        if 3<=b-a<=7:pairs.append((c,a,b))
series=('20062','20162','SAP.1')
fixed=('299905','299932')
seen=set()
structure={}
flags={}
src=defaultdict(set)
def records(z,name):
    with z.open('OPRI_'+name+'.csv') as f:
        for r in csv.reader(io.TextIOWrapper(f,encoding='utf-8-sig',newline='')):
            if r and r[0] in series+fixed and r[1] in codes and '2000'<=r[2]<='2025':
                yield (r[1],r[0],int(r[2])),r[3:]
with ZipFile(archive) as z:
    for key,(x,m,q) in records(z,'DATA_NATIONAL'):
        if not x or m or (q and (key[1]!='SAP.1' or q!='NAT_EST')) or Decimal(x)<=0:continue
        assert key not in seen
        seen.add(key)
        if key[1] in fixed:structure[key]=Decimal(x)
        else:flags[key]=q
    for key,(kind,s) in records(z,'METADATA'):
        if kind=='Source:Data sources':src[key].add(s)
def qualify(c,a,b,n):
    years=(a-1-n,a-1,b+1,b+1+n)
    if not all((c,k,y) in seen for k in series for y in years):return
    for k in fixed:
        v={structure.get((c,k,y)) for y in range(years[0],years[-1]+1)}
        if None in v or len(v)!=1:return
    for k in series:
        v=[src[c,k,y] for y in years]
        if len(v[0])!=1 or any(cell!=v[0] for cell in v):return
        s=next(iter(v[0])).strip()
        if s.upper() in {'','NIL','NA','N/A','UNKNOWN','NOT AVAILABLE','NOT APPLICABLE','-'}:return
        if k=='SAP.1' and not s.partition('POPULATION DATA:')[2].strip():return
    quals={flags[c,'SAP.1',y] for y in years}
    if len(quals)!=1:return
    return next(iter(quals)) or 'unflagged'
print('End year, school interval length, age flags, report pairs, systems, systems with gaps of 5–7 years')
for n in [1,2,3,4]:
    eligible={(c,a,b):qualify(c,a,b,n) for c,a,b in pairs}
    for end in (2019,2025):
        for label,allowed in [('strict',{'unflagged'}),('expanded',{'unflagged','NAT_EST'})]:
            sample=[i for i,value in eligible.items() if i[2]+n+1<=end and value in allowed]
            print(end,n,label,len(sample),len({c for c,a,b in sample}),len({c for c,a,b in sample if b-a>=5}))
