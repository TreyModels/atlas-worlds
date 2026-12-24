"""Within-country schooling and wage-employment timing, explicitly censored.

Thresholds are descriptive, not causal transition definitions. Common observed
country-years only; earliest sustained crossing requires first observed below,
then 2+ above over next <=5 years, and stays >= threshold on those observations.
Piecewise knot minimizes SSE with 5 observations each side and 5-year spans.
Country-paired bootstrap covers between-country sampling only; knot search,
left/right censoring and source/measurement error remain unresolved.
"""
import json,collections
from pathlib import Path
import numpy as np
P=Path(__file__).resolve().parent;src=Path('/Users/treymenefee/atlas-work-2026-11-23/lead_verify/mirror/data/data');meta=json.load(open(src/'meta.json'));countries={c for c,m in meta.items() if len(c)==3 and m.get('region','').strip()!='Aggregates'}
def load(name):return {(c,int(y)):float(v) for c,y,v in json.load(open(src/(name+'.json'))) if c in countries and v is not None}
W=load('wage_emp');rng=np.random.default_rng(130212);out=[];country=[]
def cross(year,v,thr):
 if v[0]>=thr:return None,'left_censored',None
 for j in range(1,len(v)):
  if v[j]>=thr and v[j-1]<thr:
   post=(year>=year[j])&(year<=year[j]+5)
   if post.sum()>=2 and np.all(v[post]>=thr):return int(year[j]),'observed_interval',int(year[j-1])
 return None,'no_sustained_crossing',None
def knot(year,v):
 best=None
 for k in year[5:-5]:
  left=year<=k;right=year>=k
  if left.sum()<5 or right.sum()<5 or k-year[0]<5 or year[-1]-k<5:continue
  X=np.column_stack([np.ones(len(year)),year-year[0],np.maximum(year-k,0)]);b=np.linalg.lstsq(X,v,rcond=None)[0];err=v-X@b;s=float(err@err)
  if best is None or s<best[0]:best=(s,int(k),float(b[1]),float(b[1]+b[2]))
 return best
def bootstrap(v):
 a=np.asarray(v,float)
 if len(a)<2:return None
 z=rng.integers(0,len(a),(10000,len(a)));est=np.median(a[z],axis=1);return [float(np.median(a)),*[float(q) for q in np.quantile(est,[.025,.975])]]
for measure in ['sec','lsc']:
 S=load(measure); grouped=collections.defaultdict(list)
 for c,y in S.keys()&W.keys():grouped[c].append((y,S[c,y],W[c,y]))
 eligible={c:sorted(v) for c,v in grouped.items() if len(v)>=10 and max(z[0] for z in v)-min(z[0] for z in v)>=10}
 for st in (40,50,60):
  for wt in (40,50,60):
   status=collections.Counter();diff=[];order=collections.Counter()
   for c,rows in eligible.items():
    a=np.array(rows,float);yr=a[:,0].astype(int);ts,ss,ls=cross(yr,a[:,1],st);tw,sw,lw=cross(yr,a[:,2],wt);status[ss+'|'+sw]+=1
    country.append({'measure':measure,'school_threshold':st,'wage_threshold':wt,'country':c,'school_cross_upper':ts,'school_cross_lower':ls,'wage_cross_upper':tw,'wage_cross_lower':lw,'school_status':ss,'wage_status':sw,'n_common_years':len(yr),'start':int(yr[0]),'end':int(yr[-1])})
    if ts is not None and tw is not None:
     diff.append(tw-ts);order['school_first_certain' if ts<=lw else 'wage_first_certain' if tw<=ls else 'intervals_overlap']+=1
   out.append({'measure':measure,'school_threshold':st,'wage_threshold':wt,'countries_with_10years':len(eligible),'status':dict(status),'both_observed':len(diff),'interval_order':dict(order),'wage_minus_school_years_median_and_country_bootstrap_95':bootstrap(diff),'school_before_wage':sum(d>0 for d in diff),'same':sum(d==0 for d in diff),'wage_before_school':sum(d<0 for d in diff)})
 knots=[];exclusions=collections.Counter()
 for c,rows in eligible.items():
  a=np.array(rows,float);yr=a[:,0].astype(int);s=knot(yr,a[:,1]);w=knot(yr,a[:,2])
  if s and w:knots.append({'country':c,'school_knot':s[1],'wage_knot':w[1],'wage_minus_school':w[1]-s[1],'school_slope_before_after':s[2:],'wage_slope_before_after':w[2:],'n_common_years':len(yr)})
  else:exclusions['no_eligible_knot']+=1
 d=[z['wage_minus_school'] for z in knots];out.append({'measure':measure,'test':'piecewise_knot','countries':len(knots),'exclusions':dict(exclusions),'wage_minus_school_years_median_and_country_bootstrap_95':bootstrap(d),'school_knot_before_wage':sum(v>0 for v in d),'same':sum(v==0 for v in d),'wage_knot_before_school':sum(v<0 for v in d),'country_knots':knots})
obj={'method':'Observed common years only; >=10 shared observations over >=10 years; thresholds 40/50/60 across each variable with at least two threshold-sustaining observations within five years; first observation above threshold is left-censored; earlier observation brackets crossing. Piecewise linear knot exploratory, >=5 points and 5-year span each side. Country bootstrap of median paired differences, 10,000 draws seed 130212.','data':'sec secondary GER SE.SEC.ENRR; lsc lower-secondary completion SE.SEC.CMPT.LO.ZS; wage_emp wage and salaried employment (% of total employment) SL.EMP.WORK.ZS. Wage employment is not a validated formal employment measure. Source archived WDI snapshot, wage begins 1991.','caveats':'Selected observable countries, threshold definitions, intermittent annual data, possible reversals and left/right censoring bias timing. First above observed year is an interval-censored bound, not actual crossing. Bootstrap omits measurement and knot-search uncertainty; change points are selected in sample and need not identify a structural break. No causal claim.','results':out,'country_thresholds':country};(P/'results.json').write_text(json.dumps(obj,indent=2)+'\n');print('result rows',len(out),'country threshold rows',len(country));
for r in out:
 if r.get('test')=='piecewise_knot' or (r.get('school_threshold')==50 and r.get('wage_threshold')==50):print({k:v for k,v in r.items() if k!='country_knots'})
