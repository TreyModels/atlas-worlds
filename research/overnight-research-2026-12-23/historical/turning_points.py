import csv,json,collections,math,statistics
from pathlib import Path
meta=json.load(open('/Users/treymenefee/atlas-work-2026-11-23/lead_verify/mirror/data/data/meta.json'));valid={c for c,v in meta.items() if len(c)==3 and v.get('region','').strip()!='Aggregates'}
def solve(A,b):
 n=len(b);a=[list(A[i])+[b[i]] for i in range(n)]
 for j in range(n):
  p=max(range(j,n),key=lambda i:abs(a[i][j]));a[j],a[p]=a[p],a[j]
  if abs(a[j][j])<1e-10:return None
  v=a[j][j];a[j]=[x/v for x in a[j]]
  for i in range(n):
   if i!=j:
    v=a[i][j];a[i]=[x-v*y for x,y in zip(a[i],a[j])]
 return [a[i][-1] for i in range(n)]
def fit(rows,k=None):
 X=[[1.,float(t-1900)]+([float(max(0,t-k))] if k is not None else []) for t,y in rows];y=[v for t,v in rows];p=len(X[0]);A=[[sum(r[i]*r[j] for r in X) for j in range(p)] for i in range(p)];b=[sum(r[i]*v for r,v in zip(X,y)) for i in range(p)];beta=solve(A,b)
 if beta is None:return None
 return sum((v-sum(a*b for a,b in zip(r,beta)))**2 for r,v in zip(X,y)),beta
res={}
for f in sorted((Path('anchors')).glob('*.csv')):
 D=collections.defaultdict(dict)
 for r in csv.DictReader(f.open()):
  try:
   c=r['Code'];t=int(r['Year']);v=float(list(r.values())[3]);
   if c in valid and 1900<=t<=1970 and math.isfinite(v):D[c][t]=v
  except (ValueError,KeyError):pass
 blocks=[]
 for c,d in D.items():
  rows=sorted(d.items())
  if len(rows)<12 or rows[0][0]>1920 or rows[-1][0]<1970:continue
  baseline=fit(rows)
  if baseline is None or baseline[0]<=1e-12:continue
  candidates=[]
  for k in range(1910,1961,5):
   if sum(t<=k for t,y in rows)<3 or sum(t>k for t,y in rows)<3:continue
   r=fit(rows,k)
   if r:candidates.append((r[0],k,r[1]))
  if not candidates:continue
  e,k,b=min(candidates);blocks.append({'code':c,'region':meta[c].get('region','').strip(),'best_year':k,'pre_slope':b[1],'post_slope':b[1]+b[2],'sse_reduction_fraction':1-e/baseline[0]})
 res[f.name]={'countries':len(blocks),'breakpoint_counts':dict(sorted(collections.Counter(r['best_year'] for r in blocks).items())),'median_best_year':statistics.median([r['best_year'] for r in blocks]) if blocks else None,'median_in_sample_sse_reduction':statistics.median([r['sse_reduction_fraction'] for r in blocks]) if blocks else None,'blocks':blocks,'status':'complete' if blocks else 'inconclusive'}
Path('turning_points.json').write_text(json.dumps({'design':'Country-specific continuous two-line fit, candidate knots 1910..1960 every 5 years, >=3 values each side, >=12 total, coverage <=1920 and >=1970; choose minimum in-sample SSE.','limitations':'Exploratory candidate search inherently improves in-sample fit; no causal change-point test, no selection-adjusted uncertainty, and historical reconstructions may smooth/use future inputs. Not extrapolative validation.','results':res},indent=2)+'\n')
for k,v in res.items():print(k,v['status'],v['countries'],v['median_best_year'],v['median_in_sample_sse_reduction'],v['breakpoint_counts'])
