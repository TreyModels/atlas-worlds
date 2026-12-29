"""Independent public-accounts audit. No collector or accounts code imported."""
from pathlib import Path
from statistics import median, quantiles
from collections import defaultdict
from io import BytesIO
from zipfile import ZipFile
import hashlib, json
import pandas as pd
source=Path(__file__).resolve().parents[1]/'aid_sources'/'sources'
ids={r['id'] for r in json.loads((source/'countries.json').read_bytes())[1] if r['region']['id']!='NA'}
raw=(source/'efw.zip').read_bytes()
print('Archive SHA256',hashlib.sha256(raw).hexdigest())
with ZipFile(BytesIO(raw)) as z:
 data=z.read('EFW2024_1021/efwdatabase_full.dta')
v=['iso3','year','b_educ','b_educ_foreign','b_total_expend','b_total_expend_foreign']
rows=pd.read_stata(BytesIO(data),columns=v,convert_categoricals=False)
d=defaultdict(list)
for c,t,e,f,g,h in rows[v].itertuples(index=False,name=None):
 if c in ids and e>0 and g>0 and 0<=f<=e and 0<=h<=g:
  good=f-h<=1e-6*g and e-g<=1e-6*g and (e-f)-(g-h)<=1e-6*g
  d[c].append((t,good,100*f/e,100*h/g,100*f/e-100*(h-f)/(g-e) if good and g>e else None))
for spec in ('common','nested','five','later','positive'):
 for j in (2,3,4):
  out=[]
  for c,r in sorted(d.items()):
   if spec=='five' and len(r)<5:continue
   if spec=='positive' and not any(x[2]>0 for x in r):continue
   values=[x[j] for x in r if (spec=='common' or x[1]) and (spec!='later' or x[0]>=2015) and x[j]!=None]
   if values:out.append(values)
  m=list(map(median,out))
  print(spec,['education','budget','difference'][j-2],sum(map(len,out)),len(out),[round(q,8) for q in quantiles(m,n=4,method='inclusive')],[sum(v>=k for v in m) for k in [5,10,25,50]],sum(max(x)>=10 for x in out))
print('Rejected',[(i,int(r[0])) for i in d for r in d[i] if not r[1]])
