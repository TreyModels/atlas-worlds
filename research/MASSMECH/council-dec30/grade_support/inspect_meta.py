from collections import Counter,defaultdict
from pathlib import Path
from zipfile import ZipFile
import csv,io,sys
f=ZipFile(sys.argv[1])
codes=['21516','20062','41940','20064','GTVP.2.GPV','GTVP.2.V','299905','299932','999975','999976']
prefix=tuple(b'"'+v.encode()+b'",' for v in codes)
flags=defaultdict(Counter)
md=defaultdict(Counter)
for part in ['DATA_NATIONAL','METADATA']:
 with f.open('OPRI_'+part+'.csv') as data:
  for line in data:
   if line.startswith(prefix):
    row=next(csv.reader([line.decode('utf-8')]))
    i,c,y=row[:3]
    if not 1998<=int(y)<=2024: continue
    if part=='DATA_NATIONAL':flags[i][tuple(row[4:])]+=1
    else:md[i,row[3]][row[4]]+=1
for k,v in sorted(flags.items()):print('FLAGS',k,v)
for k,v in sorted(md.items()):
 if k[0] in codes[:6]: print(k, len(v),v.most_common(4))
