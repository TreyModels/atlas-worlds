"""Descriptive four-stage observed threshold chronology on identical annual support."""
import csv,json,collections,itertools
from pathlib import Path
import numpy as np
p=Path(__file__).resolve().parent;src=Path('/Users/treymenefee/atlas-work-2026-11-23/lead_verify/mirror/data/data');meta=json.load(open(src/'meta.json'));valid={c for c,m in meta.items() if len(c)==3 and m.get('region','').strip()!='Aggregates'}
def old(name):return {(c,int(y)):float(v) for c,y,v in json.load(open(src/(name+'.json'))) if c in valid and v is not None}
D={k:old(k) for k in ('u5mr','fertility','sec')};D['dtp3']={}
with open(p.parent/'expanded_matrix/owid/dtp.csv') as f:
 r=csv.reader(f);next(r)
 for z in r:
  if len(z)>3 and z[1] in valid and z[3]:
   try:D['dtp3'][(z[1],int(z[2]))]=float(z[3])
   except (ValueError,TypeError):pass
common=collections.defaultdict(list)
for k in set.intersection(*(set(v) for v in D.values())):
 c,y=k;common[c].append((y,*(D[v][k] for v in ('dtp3','u5mr','fertility','sec'))))
eligible={c:sorted(v) for c,v in common.items() if len(v)>=10 and max(r[0] for r in v)-min(r[0] for r in v)>=10};rng=np.random.default_rng(121441);scenarios=[];records=[]
def cross(year,v,k,direction):
 ok=v>=k if direction=='up' else v<=k
 if ok[0]:return {'status':'left_censored','first_year':int(year[0]),'first_value':float(v[0])}
 candidate=False
 for j in range(1,len(v)):
  if ok[j] and not ok[j-1]:
   candidate=True;post=(year>=year[j])&(year<=year[j]+5)
   if post.sum()>=2 and ok[post].all():return {'status':'observed','lower_year':int(year[j-1]),'upper_year':int(year[j]),'value_before':float(v[j-1]),'value_after':float(v[j])}
 return {'status':'not_sustained' if candidate else 'no_crossing'}
for d,m,f,s in itertools.product((50,80),(30,50),(3,4),(50,80)):
 counts=collections.Counter();definite=[];classification=[]
 for c,rows in eligible.items():
  a=np.array(rows,float);years=a[:,0].astype(int);events=[cross(years,a[:,j],thr,dr) for j,thr,dr in ((1,d,'up'),(2,m,'down'),(3,f,'down'),(4,s,'up'))];observed=all(e['status']=='observed' for e in events);inversions=[]
  if observed:
   for i in range(4):
    for k in range(i+1,4):
     if events[k]['upper_year']<=events[i]['lower_year']:inversions.append([i,k])
   correct=all(events[i]['upper_year']<=events[i+1]['lower_year'] for i in range(3));cl='definite_break' if inversions else 'sequence_observed' if correct else 'overlapping_intervals'
  else:cl='censored_or_unobserved'
  counts[cl]+=1;classification.append(cl)
  rec={'thresholds':[d,m,f,s],'country':c,'region':meta[c].get('region'),'classification':cl,'inversions':inversions,'events':dict(zip(('dtp3','u5mr','fertility','sec'),events)),'common_n':len(years),'start':int(years[0]),'end':int(years[-1])};records.append(rec)
  if cl=='definite_break':definite.append(c)
 z=np.array([v=='definite_break' for v in classification],float)
 if len(z)>1:
  draw=rng.integers(0,len(z),(5000,len(z)));ci=np.quantile(z[draw].mean(axis=1),[.025,.975]).tolist()
 else:ci=None
 scenarios.append({'thresholds':[d,m,f,s],'eligible_countries':len(eligible),'class_counts':dict(counts),'definite_break_countries':sorted(definite),'observed_break_fraction_of_eligible':float(z.mean()) if len(z) else None,'conditional_country_bootstrap95':ci})
obj={'threshold_order':'DTP3 at least 50/80%, under-five mortality at most 30/50 per 1000, TFR at most 3/4 births/woman, secondary GER at least 50/80%; thresholds are descriptive, not universal milestones. Primary illustrative scenario 50,50,4,50; 15 sensitivity combinations.','support':'Same observed country-years for all four; at least ten observations spanning ten years; no interpolation. Observed crossing requires >=2 favorable observations and no contrary observed value within 5 years; interval is (previous observed, first favorable].','order_rule':'Fully observed four intervals only; definite inversion if a later-stage interval ends no later than an earlier-stage lower bound. Strict ordering only if each earlier interval ends no later than following lower bound; overlapping intervals ambiguous. Any missing or left-censored is unresolved, even if some partial order is known.','limits':'Modelled and survey-based national estimates, 1980+ DTP measurement, unequal years, age cohorts, changes in indicator definitions, censored early transitions, short follow-up and threshold choice. Recorded-year intervals need not contain true continuous-time crossings, and bootstrap omits source, trajectory and selection uncertainty. Not a causal ordering, mechanism test, or population prevalence.','scenarios':scenarios,'country_records':records}
(p/'four_stage_results.json').write_text(json.dumps(obj,indent=2)+'\n');print('eligible',len(eligible),'scenarios',len(scenarios),'records',len(records));
for z in scenarios:print(z['thresholds'],z['class_counts'],'break_examples',z['definite_break_countries'][:10])
