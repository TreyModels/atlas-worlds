"""Reproduce the paired gap result and test temporal overlap and source agreement.

Reads only national aggregate snapshots. See README for estimands and limitations.
"""
from pathlib import Path
import hashlib
import json
import numpy as np
import pandas as pd

OUT = Path(__file__).resolve().parent
REPO = OUT.parent
LOCAL = Path.home() / 'overnight-research-local'
modern_path = LOCAL / 'education-sequence/primary_net.csv'
history_path = LOCAL / 'education-onset/history/LeeLee_v1.dta'
episodes_path = REPO / 'education-onset/history/episodes.csv'
meta_path = Path.home() / 'atlas-work-2026-11-23/lead_verify/mirror/data/data/meta.json'
countries = {k for k,v in json.loads(meta_path.read_text()).items() if v['region'] != 'Aggregates'}
modern = pd.read_csv(modern_path).dropna(subset=['Code','Girls'])
modern = modern[modern.Code.isin(countries)].rename(columns={'Code':'code','Year':'year','Girls':'value'})
def windows(frame):
    a = frame[['code','year','value']].copy()
    b = a.rename(columns={'value':'end'}).copy()
    b.year -= 10
    a = a.merge(b, on=['code','year'], validate='one_to_one')
    a = a[a.year.between(1995,2015)].copy()
    a['gain'] = a.end-a.value
    a['closed'] = a.gain/(100-a.value)
    return a

w = windows(modern)
low = w[w.value.ge(80)&w.value.lt(90)]
high = w[w.value.ge(90)&w.value.lt(95)]
country_median = low.groupby('code').closed.median().to_frame('low').join(high.groupby('code').closed.median().to_frame('high')).dropna()
records=[]
for code in sorted(set(low.code)&set(high.code)):
    a=low[low.code==code].sort_values('year')
    b=high[high.code==code].sort_values('year')
    # First low window with a subsequent high window that does not overlap.
    found=False
    for x in a.itertuples():
        possible=b[b.year >= x.year+10]
        if len(possible):
            y=possible.iloc[0]
            records.append(dict(code=code,low_year=int(x.year),high_year=int(y.year),low_base=x.value,high_base=y.value,low_closed=x.closed,high_closed=y.closed))
            found=True
            break
    if not found:
        continue
nonoverlap=pd.DataFrame(records)
nonoverlap.to_csv(OUT/'nonoverlap_pairs.csv',index=False)

# Historical comparisons on exactly the same country-years and dates as selected
# modern windows.  The windows are chosen by modern enrolment, not Lee-Lee level.
names=pd.read_csv(episodes_path)[['country','code']].drop_duplicates()
h=pd.read_stata(history_path,convert_categoricals=False)
h=h[h.sex=='F'][['country','year','pri']].merge(names,on='country',validate='many_to_one')
h=h.rename(columns={'pri':'value'})
h=h.dropna(subset=['value','code'])
hist=windows(h)
rows=[]
for x in nonoverlap.itertuples(index=False):
    a=hist[(hist.code==x.code)&(hist.year==x.low_year)]
    b=hist[(hist.code==x.code)&(hist.year==x.high_year)]
    if len(a)==1 and len(b)==1 and a.iloc[0].value < 100 and b.iloc[0].value < 100:
        rows.append(dict(code=x.code, low_year=x.low_year, high_year=x.high_year,
                         modern_low=x.low_closed,modern_high=x.high_closed,
                         historical_low=a.iloc[0].closed,historical_high=b.iloc[0].closed,
                         historical_low_base=a.iloc[0].value,historical_high_base=b.iloc[0].value))
same=pd.DataFrame(rows,columns=['code','low_year','high_year','modern_low','modern_high','historical_low','historical_high','historical_low_base','historical_high_base'])
same.to_csv(OUT/'matched_source_pairs.csv',index=False)
joined=w.merge(hist,on=['code','year'],suffixes=('_modern','_historical'),validate='one_to_one')
joined=joined[(joined.value_modern>=80)&(joined.value_modern<95)&(joined.value_historical<100)].copy()
joined.to_csv(OUT/'matched_source_windows.csv',index=False)
# A country-level index, preserving all statuses rather than assigning false dates.
milestones=pd.read_csv(REPO/'education-sequence/milestones.csv')
accel=pd.read_csv(REPO/'education-onset/terra/results.csv')
indicators={'primary_net_female':('primary','Girls'),'primary_net_male':('primary','Boys'),
            'lower_secondary_net_enrolment_female':('lower','Girls'),'lower_secondary_net_enrolment_male':('lower','Boys'),
            'upper_secondary_net_enrolment_female':('upper','Girls'),'upper_secondary_net_enrolment_male':('upper','Boys'),
            'tertiary_gross_enrolment_female':('tertiary','Girls'),'tertiary_gross_enrolment_male':('tertiary','Boys')}
accel=accel[accel.window==5].copy()
accel['level']=accel.indicator.map(lambda x: indicators.get(x,(None,None))[0])
accel['sex']=accel.indicator.map(lambda x: indicators.get(x,(None,None))[1])
accel=accel.rename(columns={'country':'code'})
accel=accel[['code','level','sex','education_status','education_year','fertility_status','fertility_year','u5mr_status','u5mr_year','n_common','largest_gap']]
milestones.merge(accel,on=['code','level','sex'],how='left',validate='many_to_one').to_csv(OUT/'country_milestone_index.csv',index=False)
def summary(df,l,r):
    d=df[r]-df[l]
    return {'countries':int(len(d)),'slower':int((d<0).sum()),'ties':int((d==0).sum()),'median_difference':float(d.median()) if len(d) else None}
out={'original_median_pair':summary(country_median,'low','high'),
     'nonoverlap_first_pair':summary(nonoverlap,'low_closed','high_closed'),
     'same_country_years_modern':summary(same,'modern_low','modern_high'),
     'same_country_years_historical':summary(same,'historical_low','historical_high'),
     'matched_source_windows':{'rows':len(joined),'countries':int(joined.code.nunique()),
       'median_modern_baseline':float(joined.value_modern.median()),
       'median_historical_baseline':float(joined.value_historical.median()),
       'median_modern_closure':float(joined.closed_modern.median()),
       'median_historical_closure':float(joined.closed_historical.median()),
       'historical_end_exactly_100':int((joined.end_historical==100).sum()),
       'opposite_gain_signs':int((joined.gain_modern*joined.gain_historical<0).sum())},
     'sha256':{str(p):hashlib.sha256(p.read_bytes()).hexdigest() for p in (modern_path,history_path,episodes_path,meta_path)}}
(OUT/'results.json').write_text(json.dumps(out,indent=2)+'\n')
print(json.dumps(out,indent=2))
