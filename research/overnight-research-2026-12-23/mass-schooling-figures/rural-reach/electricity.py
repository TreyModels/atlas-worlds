"""Reconstruct intervals for the first recorded 20% and 50% enrolment milestones."""
from pathlib import Path
from itertools import combinations
import json
import numpy as np
import pandas as pd
out=Path(__file__).resolve().parent
raw=Path.home()/'overnight-research-local'
src=raw/'rural-onset'
meta=json.loads((Path.home()/'deepseek-local/atlas-discovery/data/source_panel/meta.json').read_text())
countries={c for c,v in meta.items() if v['region'].strip()!='Aggregates'}

def read(key):
    m,data=json.loads((src/(key+'.json')).read_text())
    assert m['pages']==1
    return pd.DataFrame([(r['countryiso3code'],int(r['date']),r['value']) for r in data
        if r['countryiso3code'] in countries and r['value'] is not None],
        columns=['code','year','value']).sort_values(['code','year'])

electric=read('electric')
gdp=pd.read_csv(next((raw/'historical/anchors').glob('gdp-per-capita-maddison*.csv'))).rename(columns={'Code':'code','Year':'year'})
income=gdp.set_index(['code','year'])['GDP per capita']
history=pd.read_csv(out.parents[1]/'global-history-dec26/historical_cells.csv')
rows=[]
for stage,key in [('pri','SE.PRM.ENRR'),('sec','SE.SEC.ENRR'),('ter','SE.TER.ENRR')]:
    for source,tab,maxgap in [('WDI',read(key),3),('historical',history[history.stage==stage].rename(columns={'enrolment':'value'}),5)]:
        for code,g in tab.groupby('code'):
            g=g.sort_values('year'); yrs=g.year.to_numpy(); rates=g.value.to_numpy()
            hits=np.flatnonzero(rates>=20)
            r=dict(source=source,stage=stage,code=code,status='never observed at 20',eligible=False)
            rows.append(r)
            if not len(hits):continue
            i=hits[0]
            if i==0 or yrs[i]-yrs[i-1]>maxgap:
                r.update(status='left censored or long gap at entry');continue
            left,start=yrs[i-1:i+1]
            r.update(status='bounded start',start=start,left=left,baseline=rates[i],last=yrs[-1])
            elec=electric[(electric.code==code)&electric.year.between(left-4,left)]
            if elec.empty:continue
            inc=income.get((code,left),np.nan)
            if not np.isfinite(inc) or inc<=0:continue
            # Earliest and latest possible time to first recorded 50%, capped at 10 years.
            # These bounds describe sustained/observed progress under no hidden reversals.
            finish=np.flatnonzero(rates[i:]>=50)
            if len(finish):
                k=i+finish[0]; earliest=max(0,yrs[k-1]-start);latest=yrs[k]-left
            else:
                earliest=max(0,yrs[-1]-start);latest=np.inf
            r.update(eligible=True,elec=elec.iloc[-1].value,elec_year=elec.iloc[-1].year,income=inc,
                     lo=min(10,earliest),hi=min(10,latest),lo20=min(20,earliest),hi20=min(20,latest),ever_observed_50=bool(len(finish)))
d=pd.DataFrame(rows)
d.to_csv(out/'electricity_roster.csv',index=False)
matches=[]
for (source,stage),g in d[d.eligible].groupby(['source','stage']):
    edges=[]
    for a,b in combinations(g.itertuples(),2):
        if a.elec<b.elec:a,b=b,a
        delta=[(a.start-b.start)/5,np.log(a.income/b.income)/.25,(a.baseline-b.baseline)/5]
        if max(map(abs,delta))<=1 and a.elec-b.elec>=10:
            edges.append((sum(v*v for v in delta),a.code,b.code,a,b))
    used=set()
    for dist,h,l,a,b in sorted(edges,key=lambda v:v[:3]):
        if h in used or l in used:continue
        used.update([h,l])
        matches.append(dict(source=source,stage=stage,higher=h,lower=l,high_year=a.start,low_year=b.start,
                            coverage_gap=a.elec-b.elec,income_ratio=a.income/b.income,
                            starting_rate_gap=a.baseline-b.baseline,years_diff_min=a.lo-b.hi,years_diff_max=a.hi-b.lo,years20_diff_min=a.lo20-b.hi20,years20_diff_max=a.hi20-b.lo20,high_reached=a.ever_observed_50,low_reached=b.ever_observed_50))
p=pd.DataFrame(matches,columns=['source','stage','higher','lower','high_year','low_year','coverage_gap','income_ratio','starting_rate_gap','years_diff_min','years_diff_max','years20_diff_min','years20_diff_max','high_reached','low_reached'])
p.to_csv(out/'electricity_pairs.csv',index=False)
summary=d.groupby(['source','stage']).agg(roster=('code','size'),bounded=('status',lambda x:(x=='bounded start').sum()),eligible=('eligible','sum')).join(p.groupby(['source','stage']).agg(pairs=('higher','size'),min_mean_difference=('years_diff_min','mean'),max_mean_difference=('years_diff_max','mean')))
summary.pairs=summary.pairs.fillna(0).astype(int)
summary.to_csv(out/'electricity_summary.csv');print(summary.to_string())

# Truncate both source records at the same number of years after the recorded start.
annual=read('SE.TER.ENRR')
same=[]
for v in p[p.source.eq('WDI') & p.stage.eq('ter')].itertuples():
    records=[]
    for code,onset in [(v.higher,v.high_year),(v.lower,v.low_year)]:
        g=annual[annual.code.eq(code) & annual.year.ge(onset)].copy()
        g['elapsed']=g.year-onset
        records.append(g)
    shared=sorted(set(records[0].elapsed)&set(records[1].elapsed))
    hits=[]
    for g in records:
        hits.append(g[g.elapsed.isin(shared)].value.ge(50).any())
    same.append(dict(higher=v.higher,lower=v.lower,last_common_year_after_start=max(shared),
        common_observations=len(shared),higher_crossed=hits[0],lower_crossed=hits[1]))
common=pd.DataFrame(same)
common.to_csv(out/'equal_followup.csv',index=False)
print(common.to_string(index=False))
