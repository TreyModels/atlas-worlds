"""Find supported inversions even when other of four stages are censored."""
import json,collections
from pathlib import Path
p=Path(__file__).resolve().parent;j=json.load(open(p/'four_stage_results.json'));out=[]
for scenario in j['scenarios']:
 records=[r for r in j['country_records'] if r['thresholds']==scenario['thresholds']];counts=collections.Counter();examples=[]
 for r in records:
  names=('dtp3','u5mr','fertility','sec');e=[r['events'][x] for x in names];inv=[{'proposed_earlier':names[i],'proposed_later':names[k],'earlier_interval':[e[i]['lower_year'],e[i]['upper_year']],'later_interval':[e[k]['lower_year'],e[k]['upper_year']]} for i in range(4) for k in range(i+1,4) if e[i]['status']=='observed' and e[k]['status']=='observed' and e[k]['upper_year']<=e[i]['lower_year']]
  label='partial_inversion' if inv and r['classification']=='censored_or_unobserved' else 'unresolved' if r['classification']=='censored_or_unobserved' else r['classification'];counts[label]+=1
  if inv:examples.append({'country':r['country'],'classification':label,'inversions':inv,'events':r['events'],'common_n':r['common_n'],'start':r['start'],'end':r['end']})
 out.append({'thresholds':scenario['thresholds'],'counts':dict(counts),'countries_with_observed_inversion':sorted(examples,key=lambda z:z['country'])})
(p/'partial_order_results.json').write_text(json.dumps({'method':'Recorded-year bracketing for pairs of observed qualifying events, even when other stages are censored. Not a causal test. Unresolved includes all other censored/unobserved patterns.','results':out},indent=2)+'\n');print('primary',next(x['counts'] for x in out if x['thresholds']==[50,50,4,50]))
