"""Replicate main three-year cells from national public UIS files, standard Python."""
import csv,io,gzip,zipfile,sys
from collections import defaultdict,Counter
from decimal import Decimal as D
from pathlib import Path
sdg,opri,frame=map(Path,sys.argv[1:])
with gzip.open(frame,'rt') as f:
 regions={r['code']:r['region'] for r in csv.DictReader(f)}
assert len(regions)==217
levels=[('200'+s,'201'+s,'PTRHC.'+str(i),'TRTP.'+str(i)) for i,s in enumerate(('62','64','70'),1)]
wanted=set(sum(levels,()))
data={}
meta=defaultdict(set)
flags=Counter()
types=Counter()
for filename,prefix in ((sdg,'SDG'),(opri,'OPRI')):
 with zipfile.ZipFile(filename) as z:
  for ff in ('DATA_NATIONAL','METADATA'):
   with z.open(prefix+'_'+ff+'.csv') as stream:
    for row in csv.reader(io.TextIOWrapper(stream,encoding='utf-8-sig',newline='')):
     if not row or row[0] not in wanted or row[1] not in regions or not '2000'<=row[2]<='2025':continue
     k=(row[0],row[1],int(row[2]))
     if ff=='DATA_NATIONAL':
      flags[tuple(row[4:])]+=1
      if any(row[4:]) or not row[3]:continue
      val=D(row[3])
      if val<=0 or (k[0].startswith('TRTP') and val>100):continue
      assert k not in data
      data[k]=val
     else:
      types[row[3]]+=1
      meta[k].add((row[3],row[4].strip()))
   print(prefix,ff,len(data),len(meta),flush=True)
print(flags,types,flush=True)
for sn,ids in enumerate(levels,1):
 reports=[]
 gate=[]
 for c in sorted(regions):
  for t in range(2000,2023):
   keys=[(v,c,y) for y in (t,t+3) for v in ids]
   if any(k not in data for k in keys):continue
   p,t0,r,s,q,t1,u,w=map(data.get,keys)
   if abs(p-t0*r)*10000>r*t0 or abs(q-t1*u)*10000>u*t1:continue
   sources=[{x for label,x in meta[k] if label=='Source:Data sources'} for k in keys]
   if any(len(source)!=1 or '' in source for source in sources) or len(set.union(*sources))!=1:continue
   notes={(typ,x) for k in keys for typ,x in meta[k] if typ!='Source:Data sources'}
   if notes:continue
   gate.append(c)
   if q*100>=p*102 and u*100<=r*98:
    reports.append((c,t,'down' if w<=s-2 else 'up' if w>=s+2 else 'small'))
 print('stage',sn,'full',len(gate),len(set(gate)),len({regions[c] for c in gate}),'main',len(reports),len({c for c,t,d in reports}),Counter(d for c,t,d in reports),'down systems',len({c for c,t,d in reports if d=='down'}),flush=True)
 expected=[(1004,127,155,62,38,24,75,42),(450,76,85,39,17,12,43,25),(397,70,82,38,17,14,40,25)][sn-1]
 freq=Counter(d for c,t,d in reports)
 actual=(len(gate),len(set(gate)),len(reports),len({c for c,t,d in reports}),freq['down'],len({c for c,t,d in reports if d=='down'}),freq['small'],freq['up'])
 assert actual==expected, (sn,actual)
