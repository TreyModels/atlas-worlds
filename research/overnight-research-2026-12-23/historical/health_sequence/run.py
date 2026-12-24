"""Observed country-level health and under-five mortality threshold ordering."""
import csv,json,collections
from pathlib import Path
import numpy as np
P=Path(__file__).resolve().parent;D=P.parent/'expanded_matrix/owid';base=Path('/Users/treymenefee/atlas-work-2026-11-23/lead_verify/mirror/data/data');meta=json.load(open(base/'meta.json'));countries={c for c,m in meta.items() if len(c)==3 and m.get('region','').strip()!='Aggregates'};Y={(c,int(y)):float(v) for c,y,v in json.load(open(base/'u5mr.json')) if c in countries and v is not None};rng=np.random.default_rng(516234);specs=[('dtp3','dtp',50,'up'),('dtp3','dtp',80,'up'),('measles_vaccine','measles',50,'up'),('measles_vaccine','measles',80,'up'),('safe_water','water',50,'up'),('safe_water','water',80,'up'),('safe_sanitation','sanitation',50,'up'),('safe_sanitation','sanitation',80,'up'),('stunting','stunting',20,'down'),('stunting','stunting',30,'down')];cache={};out=[];records=[]
def crossing(year,v,threshold,direction):
 favorable=v>=threshold if direction=='up' else v<=threshold
 if favorable[0]:return None,None,'left_censored'
 candidates=0
 for i in range(1,len(year)):
  if favorable[i] and not favorable[i-1]:
   candidates+=1;mask=(year>=year[i])&(year<=year[i]+5)
   if mask.sum()>=2 and favorable[mask].all():return int(year[i-1]),int(year[i]),'observed_interval'
 return None,None,'not_observed_or_sustained' if candidates else 'no_crossing'
for variable,filename,threshold,direction in specs:
 if filename not in cache:
  d={}
  with open(D/(filename+'.csv')) as f:
   reader=csv.reader(f);next(reader)
   for r in reader:
    if len(r)>3 and r[1] in countries and r[3]:
     try:d[(r[1],int(r[2]))]=float(r[3])
     except (TypeError,ValueError):pass
  cache[filename]=d
 X=cache[filename];common=collections.defaultdict(list)
 for c,y in X.keys()&Y.keys():common[c].append((y,X[c,y],Y[c,y]))
 eligible={c:sorted(v) for c,v in common.items() if len(v)>=10 and max(z[0] for z in v)-min(z[0] for z in v)>=10}
 for mortality_threshold in (30,50):
  status=collections.Counter();order=collections.Counter();diff=[]
  for c,data in eligible.items():
   a=np.array(data,float);years=a[:,0].astype(int);xl,xu,xs=crossing(years,a[:,1],threshold,direction);yl,yu,ys=crossing(years,a[:,2],mortality_threshold,'down');status[xs+'|'+ys]+=1
   if xu is not None and yu is not None:
    order['health_first_certain' if xu<=yl else 'mortality_first_certain' if yu<=xl else 'intervals_overlap']+=1;diff.append(yu-xu)
   records.append({'indicator':variable,'threshold':threshold,'direction':direction,'mortality_threshold':mortality_threshold,'country':c,'health_lower':xl,'health_upper':xu,'health_status':xs,'mortality_lower':yl,'mortality_upper':yu,'mortality_status':ys,'n_common':len(years),'start':int(years[0]),'end':int(years[-1])})
  if len(diff)>=2:
   a=np.array(diff);draw=rng.integers(0,len(a),(5000,len(a)));ci=np.quantile(np.median(a[draw],axis=1),[.025,.975]);boot=[float(np.median(a)),*ci.tolist()]
  else:boot=None
  out.append({'indicator':variable,'health_threshold':threshold,'health_direction':direction,'mortality_threshold':mortality_threshold,'eligible_countries':len(eligible),'status_counts':dict(status),'both_observed':len(diff),'interval_order':dict(order),'mortality_minus_health_recorded_year_median_and_bootstrap95':boot})
obj={'method':'Same observed country-years; >=10 common points spanning >=10 years. First observation already favorable is left-censored. Crossing bracket is (previous observed year, first favorable observed year]; require >=2 favorable observations in following five years and no contrary observed value in that window. Both observed crossings compared only if brackets nonoverlap. 5,000 paired-country bootstrap draws of recorded crossing-year median; data-dependent thresholds are exploratory.','caveats':'Descriptive selected countries; thresholds are arbitrary and differ in epidemiological meaning. Calendar gaps, early censoring, survival conditioning, source modeling and revisions, within-country sampling and threshold instability limit inference; bootstrap excludes these uncertainties and shared shocks. Mortality below 30/50 is not zero mortality, favorable direction is a label not intervention. No causal claim.','results':out,'country_records':records}
(P/'results.json').write_text(json.dumps(obj,indent=2)+'\n');print('scenarios',len(out),'country records',len(records));
for z in out:print(z['indicator'],z['health_threshold'],z['mortality_threshold'],'eligible',z['eligible_countries'],'both',z['both_observed'],'order',z['interval_order'])
