"""Count paired observations only. No funding amounts or outcomes tabulated."""
import csv
from collections import defaultdict
from hashlib import sha256
from pathlib import Path
import sys

path=Path(sys.argv[1])
assert sha256(path.read_bytes()).hexdigest()=='fcf43e90b9ea75ff8a3bc221c7fd7eb2714e91b114881edeaf1b91c544434ba4'
coverage=defaultdict(set)
labels={}
with path.open(encoding='utf-8-sig',newline='') as f:
    for r in csv.DictReader(f):
        if r['SECTOR']!='110' or r['FLOW_TYPE']!='D' or r['MEASURE']!='100' or r['DONOR']!='ALLD':
            continue
        if r['usd_million_2024']=='':
            continue
        m=r['MODALITY']
        labels[m]=r['Modality']
        coverage[m].add((r['code'],int(r['year'])))
print(labels)
for m in sorted(coverage):
    s=coverage[m]
    print(m,len(s),len(set(c for c,t in s)),min(t for c,t in s),max(t for c,t in s))
for required in [('E01','E02'),('E01','E02','A02'),('E01','E02','A02','B03')]:
    s=coverage['_T'].intersection(*(coverage[m] for m in required))
    for gap in (0,1,3):
        cut={(c,t) for c,t in s if (c,t+gap) in s}
        print('total with',required,'gap',gap,'pairs',len(cut),'systems',len({c for c,t in cut}))
