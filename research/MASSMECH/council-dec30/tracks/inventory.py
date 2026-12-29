"""Preliminary coverage and recorded precision. No changes in enrolment computed."""
from pathlib import Path
from decimal import Decimal as D
from hashlib import sha256
from zipfile import ZipFile
from collections import defaultdict, Counter
import csv, io, sys
root=Path(__file__).resolve().parent
codes=set((root.parent/'guarantees/systems.txt').read_text().split())
assert len(codes)==217
general,voc,total,staff,ages='GTVP.3.GPV','GTVP.3.V','20070','20170','SAP.3'
selected=(general,voc,total,staff,ages)
src=defaultdict(set)
flags=defaultdict(Counter)
vals={}
path=Path(sys.argv[1])
assert sha256(path.read_bytes()).hexdigest()=='eac7b6f4ae6544974337d65e444330508b44ce94885b74364e59787be659bdac'
with ZipFile(path) as z:
 for name in ['DATA_NATIONAL','METADATA']:
  with z.open('OPRI_'+name+'.csv') as raw:
   for r in csv.reader(io.TextIOWrapper(raw,encoding='utf-8-sig',newline='')):
    if not r or r[0] not in selected or r[1] not in codes or not ('2013'<=r[2]<='2024'): continue
    key=(r[1],int(r[2]),r[0])
    if name=='METADATA':
     if r[3]=='Source:Data sources':src[key].add(r[4])
    else:
     flags[r[0]][tuple(r[4:])]+=1
     if r[3] and not r[4] and not r[5]:
      assert key not in vals
      vals[key]=D(r[3])
for k in selected:
 cells=[q for q in vals if q[-1]==k]
 print(k,'statuses',flags[k])
 print('unflagged',len(cells),'number of decimal places',Counter(-vals[q].as_tuple().exponent for q in cells))
 print('most common sources',Counter(tuple(sorted(src[q])) for q in cells).most_common(3))
full=[(c,y) for c in sorted(codes) for y in range(2013,2025) if all((c,y,k) in vals for k in selected[:3])]
print('unflagged shares and total',len(full),len(set(c for c,y in full)))
print('sum check abs pp',Counter(abs(vals[c,y,general]+vals[c,y,voc]-100) for c,y in full).most_common(8))
print('same source two shares / same as total',Counter((src[c,y,voc]==src[c,y,general],src[c,y,voc]==src[c,y,total]) for c,y in full))
for c,y in full:
 if src[c,y,voc]!=src[c,y,total]:
  print('first differing source texts',[sorted(src[c,y,k]) for k in selected[:3]])
  break
