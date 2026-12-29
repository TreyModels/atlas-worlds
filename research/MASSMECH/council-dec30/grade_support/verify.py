""" independently reconstruct primary eligibility using direct CSV rows and sets."""
import csv,hashlib,io,sys
from pathlib import Path
from zipfile import ZipFile
from collections import defaultdict
root=Path(__file__).resolve().parent
archive=Path(sys.argv[1])
assert hashlib.sha256(archive.read_bytes()).hexdigest()=='7e35482e817d63b0cf638fb695f8a9fd2df9139ae830c0d13f2eba4706d50eca'
def rows(name):
    with (root/'results'/(name+'.csv')).open() as f:
        yield from csv.DictReader(f)
data=defaultdict(dict)
with ZipFile(archive) as z, z.open('OPRI_DATA_NATIONAL.csv') as f:
    for r in csv.reader(io.TextIOWrapper(f,encoding='utf-8')):
        if r[0] not in {'21516','20062','299905','299932','GTVP.2.GPV','GTVP.2.V'}:continue
        i,c,y,v,m,q=r
        if not q:data[c,int(y)][i]=float(v)
assert data['BRN',2020]['GTVP.2.GPV']==100 and data['BRN',2020]['GTVP.2.V']>0
regions=defaultdict(set); verified=defaultdict(set)
for r in rows('countries'):
    if r['sample']!='primary':continue
    c=r['code']
    for t in range(1999,2023):
        block=[data[c,i] for i in (t-1,t,t+1,t+2)]
        if any(not {'21516','20062','299905','299932'}.issubset(v) for v in block):continue
        if any(v['20062']<=0 or v['21516']<0 or v['21516']>v['20062'] for v in block):continue
        if len({(v['299905'],v['299932']) for v in block})==1:
            verified[c].add(t)
    assert verified[c]==set(map(int,r['origins'].split()))
    if len(verified[c])>=5:regions[r['region']].add(c)
assert sum(map(len,regions.values()))==145 and len(regions)==6
assert sum(len(v) for v in verified.values() if len(v)>=5)==2078
for r in rows('support'):
    tag=r['sample']
    cc=[q for q in rows('countries') if q['sample']==tag]
    cal=[q for q in rows('calendar') if q['sample']==tag]
    assert sum(int(q['windows']) for q in cc)==sum(int(q['countries']) for q in cal)==int(r['windows'])
    assert sum(int(q['windows']) for q in cc if int(q['windows'])>=5)==sum(int(q['countries_ge5']) for q in cal)==int(r['windows_ge5'])
print('Primary origins verified for 171 represented systems. All sample totals agree with calendar and country files.')
