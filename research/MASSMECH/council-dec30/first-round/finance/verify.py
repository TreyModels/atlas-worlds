"""Post-comparison extension. Check all strict measures against the chair's file."""
from contextlib import redirect_stdout
from io import StringIO
with redirect_stdout(StringIO()):
 from check import d, pd, median, quantiles, source
summary=pd.read_csv(source.parents[1]/'accounts'/'summary.csv')
for spec in ('nested','strict_five','strict_since_2015','strict_positive'):
 for j,k in enumerate(('edu','gov','difference','rest'),start=2):
  z=summary[(summary['sample']==spec)&(summary.measure==k)].iloc[0]
  y=[]
  for c,r in sorted(d.items()):
   if spec=='strict_five' and len(r)<5:continue
   if spec=='strict_positive' and not any(x[2]>0 for x in r):continue
   s=[x[j] if k!='rest' else x[2]-x[4] for x in r if x[1] and (spec!='strict_since_2015' or x[0]>=2015)]
   if s:y.append(s)
  m=list(map(median,y))
  assert len(y)==z.systems and sum(map(len,y))==z.rows
  assert max(abs(a-b) for a,b in zip(quantiles(m,n=4,method='inclusive'),z[['q25','median','q75']]))<1e-8
  for cut in (5,10,25,50):assert sum(v>=cut for v in m)==z[f'at_least_{cut}']
  assert sum(max(x)>=10 for x in y)==z.ever10
print('All 16 strict rows match on counts, quartiles, median, cutoffs and ever-10.')
