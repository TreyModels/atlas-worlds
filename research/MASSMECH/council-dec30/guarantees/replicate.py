"""Independent audit. Arguments in order February and November UIS SDG ZIPs and national frame."""
import csv,io,zipfile,gzip,sys
from decimal import Decimal as D
from collections import Counter,defaultdict
from statistics import mean
feb,nov,frame=sys.argv[1:]
with gzip.open(frame,'rt') as f: codes=set(r['code'] for r in csv.DictReader(f))
assert len(codes)==217
def read(path):
 values={}
 src=defaultdict(set)
 with zipfile.ZipFile(path) as z:
  for name in ('SDG_DATA_NATIONAL.csv','SDG_METADATA.csv'):
   with io.TextIOWrapper(z.open(name),encoding='utf-8-sig',newline='') as f:
    for r in csv.reader(f):
     if not r or not r[0].startswith('YEARS.FC.') or r[1] not in codes or not '2000'<=r[2]<='2025':continue
     k=(*r[0].split('.')[2:],r[1],int(r[2]))
     if name=='SDG_METADATA.csv':
      if r[3]=='Source:Data sources':src[k].add(r[4].strip())
     elif r[3] and not r[5]:
      v=D(r[3])
      if v>=0 and (not r[4] or (r[4]=='NIL' and v==0)):
       assert k not in values
       values[k]=v
 print('usable',len(values),'source',len(src),Counter(s for v in src.values() for s in v).most_common(4),flush=True)
 return {k:(v,next(iter(src[k]))) for k,v in values.items() if len(src[k])==1 and not (src[k]&{'','NA'})}
f,n=read(feb),read(nov)
same={k for k in f if f[k]==n.get(k)}
for level in ('1T3','02'):
 for primary,other in [('COMP','FREE'),('FREE','COMP')]:
  counts=Counter()
  windows=set()
  bysystem=defaultdict(set)
  cases=defaultdict(list)
  pos=[Counter() for i in range(3)]
  first=Counter()
  otherchange=Counter()
  for c in sorted(codes):
   for t in range(2001,2025):
    keys=[(kind,level,c,y) for kind in [primary,other] for y in (t-1,t,t+1)]
    if not same.issuperset(keys) or len({f[k][1] for k in keys})!=1:continue
    a,b,d,x,y,z=(f[k][0] for k in keys)
    windows.add(c)
    counts['all']+=1
    if a==b: counts['flat']+=1
    elif a>b:
     counts['cut']+=1
     counts['stays_cut']+=int(d<=b)
    elif d<b:counts['partial_or_reversed']+=1
    else:
     counts['retained']+=1
     cases[c].append((x>=b,y<b))
     vals=[x,y,z]
     bysystem["first"+str(next((i for i,v in enumerate(vals) if v>=b),3))].add(c)
     bysystem["rise" if y>x else "fall" if y<x else "flat"].add(c)
     if y<b:bysystem["shorter_now"].add(c)
     for i,v in enumerate(vals):pos[i]['shorter' if v<b else 'same' if v==b else 'longer']+=1
     first[next((i for i,v in enumerate(vals) if v>=b),3)]+=1
     otherchange['rise' if y>x else 'fall' if y<x else 'flat']+=1
  print(level,primary,counts,'systems',len(cases),'reach',first,'other',otherchange,'3 dates',pos)
  print("complete systems",len(windows),"distinct systems ever", {k:len(v) for k,v in bysystem.items()})
  if len(cases)>=10:
   for k in (0,1):
    raw=[int(i[k]) for cc in cases.values() for i in cc]
    print(('before','shorter at t')[k],sum(raw),'episodes',mean(raw)*100,'%, equal system %',mean(mean(int(i[k]) for i in cc) for cc in cases.values())*100)
