"""Availability only for a possible pre-pandemic comparison. No school or aid changes computed."""
import csv, io, sys
from collections import defaultdict,Counter
from hashlib import sha256
from pathlib import Path
from zipfile import ZipFile

root=Path(__file__).resolve().parent.parent
crs,release=map(Path,sys.argv[1:])
assert sha256(crs.read_bytes()).hexdigest()=='fcf43e90b9ea75ff8a3bc221c7fd7eb2714e91b114881edeaf1b91c544434ba4'
assert sha256(release.read_bytes()).hexdigest()=='eac7b6f4ae6544974337d65e444330508b44ce94885b74364e59787be659bdac'
codes=set((root/'guarantees'/'systems.txt').read_text().split())
assert len(codes)==217
aid=defaultdict(set)
with crs.open(newline='',encoding='utf-8-sig') as f:
    for r in csv.DictReader(f):
        if r['code'] not in codes or r['SECTOR']!='11220' or r['MODALITY']!='_T': continue
        if r['OBS_STATUS']!='A' or not r['usd_million_2024'].strip():continue
        k=(r['DONOR'],r['MEASURE'],r['FLOW_TYPE'])
        aid[k].add((r['code'],int(r['year'])))
P,T,A='20062','20162','SAP.1'
G=('299905','299932')
values={}
sources=defaultdict(set)
with ZipFile(release) as z:
    for kind in ['DATA_NATIONAL','METADATA']:
        with z.open('OPRI_'+kind+'.csv') as file:
            for r in csv.reader(io.TextIOWrapper(file,encoding='utf-8-sig',newline='')):
                if r[0] not in (P,T,A,*G) or r[1] not in codes: continue
                k,c,y=r[:3]
                key=(c,int(y),k)
                if kind=='METADATA':
                    if r[3]=='Source:Data sources' and r[4].strip(): sources[key].add(r[4].strip())
                elif r[3] and not r[4] and not r[5] and float(r[3])>0:
                    assert key not in values
                    values[key]=float(r[3]) if k in G else True
donors=[('ALLD','100','D'),('ALLD','100','C'),('USA','100','D'),('GBR','100','D'),('5WB002','100','D'),('5WB001','14','D')]
def report(pairs):
    by=Counter(c for c,t in pairs)
    return '/'.join(str(x) for x in (len(pairs),len(by),sum(n>=2 for n in by.values())))
def same_source(p,ids,dates):
    c,t=p
    for k in ids:
        labels={tuple(sorted(sources[c,t+j,k])) for j in dates}
        if len(labels)!=1: return False
        seq=next(iter(labels))
        if len(seq)!=1 or seq[0].upper() in {'NA','N/A','NIL','UNKNOWN','-'}:return False
        if k==A and ('POPULATION DATA:' not in seq[0] or seq[0].split('POPULATION DATA:')[-1].strip().upper() in {'NA','N/A',''}): return False
    return True
dates=range(-4,6)
endpoints=(-4,-1,2,5)
cells=aid['ALLD','100','D']
pairs={(c,t) for c,t in cells if 2002<=t<=2014 and (c,t+1) in cells}
def available(p,ids,when):
    return all((p[0],p[1]+j,k) in values for k in ids for j in when)
def fixed(p):
    return available(p,G,dates) and all(len({values[p[0],p[1]+j,k] for j in dates})==1 for k in G)
print('Dates / systems / systems with multiple dates')
print('aid_pairs',report(pairs))
for rule in ('endpoint','all_dates'):
    when=endpoints if rule=='endpoint' else dates
    ok=pairs
    for label,test in [
        ('staff_and_pupils',lambda p:available(p,(T,P),when)),
        ('age_too',lambda p:available(p,(A,),when)),
        ('stable_structure',fixed),
        ('common_staff_roll_source',lambda p:same_source(p,(T,P),when)),
        ('also_common_full_age_source',lambda p:same_source(p,(A,),when))]:
        ok={p for p in ok if test(p)}
        print(rule,label,report(ok))
