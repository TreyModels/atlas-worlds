"""Exploratory changes in window slopes; exact common support, no interpolation."""
import csv,json,collections,math
from pathlib import Path
import numpy as np
P=Path(__file__).resolve().parent
base=Path.home()/'overnight-research-local/historical';src=Path.home()/'atlas-work-2026-11-23/lead_verify/mirror/data/data'
meta=json.loads((src/'meta.json').read_text());valid={c for c,m in meta.items() if len(c)==3 and m.get('region','').strip()!='Aggregates'}
def load_old(k):return {(c,int(y)):float(v) for c,y,v in json.loads((src/(k+'.json')).read_text()) if c in valid and v is not None}
old={k:load_old(k) for k in ('fertility','u5mr')};series={}
def read_edu(path,slug):
 for sex,col in [('female','Girls'),('male','Boys')]:
  d={}
  with path.open() as f:
   for r in csv.DictReader(f):
    if r['Code'] in valid and r[col]:
     try:d[(r['Code'],int(r['Year']))]=float(r[col])
     except ValueError:pass
  series[f'{slug}_{sex}']=d
read_edu(Path.home()/'overnight-research-local/education-sequence/primary_net.csv','primary_net')
for slug in ('lower_secondary_net_enrolment','upper_secondary_net_enrolment','tertiary_gross_enrolment'):
 read_edu(next((base/'expanded_matrix/education/extract'/slug).glob('*.csv')),slug)
def slope(y,v):
 x=np.array(y,float);z=np.array(v,float);return float((x-x.mean())@(z-z.mean())/((x-x.mean())@(x-x.mean())))
def windows(years,values,w,minobs,maxgap):
 out={}
 for t in range(min(years),max(years)-w+2):
  ix=[i for i,y in enumerate(years) if t<=y<t+w]
  if len(ix)<minobs:continue
  yy=[years[i] for i in ix]
  if max(np.diff(yy),default=0)>maxgap or yy[-1]-yy[0]<w-2:continue
  out[t]=slope(yy,[values[i] for i in ix])
 return out
# A date is an observed change in slope, not necessarily a genuine start.
def detect(years,values,w,kind):
 a=windows(years,values,w,w-1,3); starts=sorted(a)
 if not starts:return {'status':'insufficient_windows'}
 # Direction turns all meaningful slopes positive; minimum slopes correspond to physical units/year.
 sign,level,delta={'education':(1,1.,0.5),'fertility':(-1,.04,.02),'u5mr':(-1,1.,.5)}[kind]
 a={k:sign*v for k,v in a.items()};first=starts[0]
 if a[first]>=level:return {'status':'already_changing_at_first_window','first_window':[first,first+w-1],'slope':sign*a[first]}
 eligible=0
 for t in starts:
  if t-w not in a or t+1 not in a:continue
  eligible+=1
  if a[t]>=level and a[t]-a[t-w]>=delta and a[t+1]>=level*.75:
   return {'status':'observed_acceleration','year':t,'prior_window':[t-w,t-1],'post_window':[t,t+w-1],'prior_slope':sign*a[t-w],'post_slope':sign*a[t],'next_slope':sign*a[t+1]}
 return {'status':'no_qualifying_acceleration' if eligible else 'insufficient_consecutive_windows','tested_positions':eligible}
records=[]
for name,d in series.items():
 common=set(d)&set(old['fertility'])&set(old['u5mr']);cs=collections.defaultdict(list)
 for c,y in common:cs[c].append(y)
 for c,years in cs.items():
  years=sorted(years)
  if len(years)<12 or years[-1]-years[0]<12:continue
  for w in (5,7):
   events={k:detect(years,[dd[(c,y)] for y in years],w,k) for k,dd in [('education',d),('fertility',old['fertility']),('u5mr',old['u5mr'])]}
   records.append({'indicator':name,'country':c,'window':w,'n_common':len(years),'first':years[0],'last':years[-1],'largest_gap':max(np.diff(years),default=0).item(),'events':events})
(P/'results.json').write_text(json.dumps({'method':'Consecutive sustained window slope acceleration; same noninterpolated annual common rows. Earliest search retrospective, not onset confidence intervals. See REPORT.','records':records},indent=2)+'\n')
with (P/'results.csv').open('w',newline='') as f:
 w=csv.writer(f);w.writerow(['indicator','country','window','n_common','first','last','largest_gap','education_status','education_year','fertility_status','fertility_year','u5mr_status','u5mr_year'])
 for r in records:w.writerow([r['indicator'],r['country'],r['window'],r['n_common'],r['first'],r['last'],r['largest_gap'],*[v for k in ('education','fertility','u5mr') for v in (r['events'][k]['status'],r['events'][k].get('year',''))]])
for w in (5,7):
 a=[r for r in records if r['window']==w];print('window',w,'country-series',len(a))
 for k in ('education','fertility','u5mr'):print(k,dict(collections.Counter(r['events'][k]['status'] for r in a)))
 for k in ('fertility','u5mr'):
  z=[r for r in a if r['events']['education']['status']==r['events'][k]['status']=='observed_acceleration'];diff=[r['events']['education']['year']-r['events'][k]['year'] for r in z];print(k,'both observed',len(z),'education earlier/equal/later',sum(x<0 for x in diff),sum(x==0 for x in diff),sum(x>0 for x in diff))
