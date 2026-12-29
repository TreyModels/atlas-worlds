"""Independent date support, national aggregates only; no outcome changes.
python3 -B check.py dates.csv /path/to/OPRI.zip
"""
from collections import Counter, defaultdict
import csv, hashlib, io, sys
from decimal import Decimal
from pathlib import Path
from zipfile import ZipFile
dates,archive=map(Path,sys.argv[1:])
assert hashlib.sha256(dates.read_bytes()).hexdigest()=='5ab2b94fba3aa97e1d00bdd4dd4fa9bcdb66975d10de82be118ce68643a5cedf'
assert hashlib.sha256(archive.read_bytes()).hexdigest()=='eac7b6f4ae6544974337d65e444330508b44ce94885b74364e59787be659bdac'
years=defaultdict(set)
with dates.open(encoding='utf-8-sig',newline='') as f:
    for r in csv.DictReader(f):
        if r['WDI']=='SP.REG.BRTH.ZS':
            t=int(r['year'])
            assert t not in years[r['code']]
            years[r['code']].add(t)
pairs=[]
for code,v in sorted(years.items()):
    ss=sorted(v)
    pairs.extend((code,a,b) for a,b in zip(ss,ss[1:]) if 3<=b-a<=7)
school=('20062','20162','SAP.1')
fixed=('299905','299932')
flags={}
structure={}
sources=defaultdict(set)

def read_rows(z,member):
    with z.open(member) as stream:
        rows=csv.reader(io.TextIOWrapper(stream,encoding='utf-8-sig',newline=''))
        next(rows)
        for r in rows:
            if r and r[0] in school+fixed and r[1] in years and '2000'<=r[2]<='2025':
                yield (r[0],r[1],int(r[2])),r[3:]
with ZipFile(archive) as z:
    for key,(x,m,q) in read_rows(z,'OPRI_DATA_NATIONAL.csv'):
        if not x or m or Decimal(x)<=0:continue
        if q and not (key[0]=='SAP.1' and q=='NAT_EST'):continue
        if key[0] in fixed:
            assert key not in structure
            structure[key]=Decimal(x)
        else:
            assert key not in flags
            flags[key]=q
    for key,(tag,s) in read_rows(z,'OPRI_METADATA.csv'):
        if key[0] in school and tag=='Source:Data sources':sources[key].add(s)

def named(s):
    return s.strip().upper() not in ('','UNKNOWN','-','NA','N/A','NIL','NOT AVAILABLE','NOT APPLICABLE')

def check(pair,span,end):
    c,a,b=pair
    first,last=a-1-span,b+1+span
    if first<2000 or last>end:return 'outside'
    endpoints=(first,a-1,b+1,last)
    for k in school:
        ks=[(k,c,y) for y in endpoints]
        if not all(u in flags for u in ks):return 'absent or flagged '+k
        if len({flags[u] for u in ks})!=1:return 'inconsistent flag '+k
        if any(len(sources[u])!=1 for u in ks):return 'missing or ambiguous source '+k
        labels=set.union(*(sources[u] for u in ks))
        if len(labels)!=1:return 'source change '+k
        label=next(iter(labels))
        if not named(label):return 'unnamed '+k
        if k=='SAP.1' and not named(label.partition('POPULATION DATA:')[2]):
            return 'population unknown'
    for k in fixed:
        values={structure.get((k,c,y)) for y in range(first,last+1)}
        if None in values or len(values)!=1:return 'incomplete or inconsistent '+k
    return 'national estimate' if flags['SAP.1',c,first] else 'unflagged'

def counts(p):
    return len(p),len({c for c,a,b in p}),len({c for c,a,b in p if b-a>=5})
print('birth records, systems, pairs, systems, systems 5-7',sum(map(len,years.values())),len(years),*counts(pairs))
for span in (1,2,3,4):
    for end in (2019,2025):
        status={p:check(p,span,end) for p in pairs}
        strict=[p for p,s in status.items() if s=='unflagged']
        both=[p for p,s in status.items() if s in ('unflagged','national estimate')]
        print(end,span,'strict',*counts(strict))
        print(end,span,'expanded',*counts(both))
        if (end,span)==(2019,3):
            print('main statuses',sorted(Counter(status.values()).items()))
            print('main gap frequencies',sorted(Counter(b-a for c,a,b in both).items()))
