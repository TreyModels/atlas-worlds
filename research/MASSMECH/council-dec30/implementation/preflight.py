"""Only availability of national school aggregates around changes in the tuition guarantee."""
import csv,io,sys
from collections import defaultdict
from pathlib import Path
from zipfile import ZipFile
from hashlib import sha256
source=Path(sys.argv[1])
root=Path(__file__).resolve().parent
assert sha256(source.read_bytes()).hexdigest()=='eac7b6f4ae6544974337d65e444330508b44ce94885b74364e59787be659bdac'
codes=set((root.parent/'guarantees'/'systems.txt').read_text().split())
with open(root.parent/'guarantees'/'events.csv',newline='') as f:
    events={(r['code'],int(r['t'])):r['other_move'] for r in csv.DictReader(f) if r['sample']=='main'
            and r['level']=='1T3' and r['extension']=='FREE'}
assert len(events)==67
levels=['1','2','3','5T8']
series={k:[p,'SAP.'+k,s,'ETOIP.'+k+'.PR'] for k,p,s in zip(levels,
        ['20062','20064','20070','25053'],['20162','20164','20170','25003'])}
wanted=set().union(*series.values())
obs=defaultdict(set)
with ZipFile(source) as z:
    with z.open('OPRI_DATA_NATIONAL.csv') as src:
        rows=csv.reader(io.TextIOWrapper(src,encoding='utf-8-sig',newline=''))
        for row in rows:
            if not row or row[0] not in wanted or row[1] not in codes:continue
            k,c,t,v,m,q=row
            if not v or q:continue
            if k.startswith('ETOIP'):
                if not (not m or (m=='NIL' and float(v)==0)) or not 0<=float(v)<=100:continue
            elif m or not float(v)>0:continue
            obs[c,int(t)].add(k)
for name,lags in [('pre_only',(-4,-1)),('both',(-4,-1,1,4)),('adjacent',(-1,1))]:
    print(name,lags)
    for level in levels:
        p,a,s,q=series[level]
        for condition,cols in [('roll_and_age',{p,a}),('also_staff',{p,a,s}),
                               ('also_private',{p,a,q}),('all_four',{p,a,s,q})]:
            sl=[(c,t) for c,t in events if all(cols<=obs[c,t+j] for j in lags)]
            print(level,condition,len(sl),len({c for c,t in sl}),*[sum(events[ct]==change for ct in sl) for change in ('longer','equal','shorter')])
