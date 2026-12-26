"""Compare bounded female crossings to contemporaries with similar schooling histories."""
import numpy as np
import pandas as pd
from transitions import OUT, HIST, DATA, ECON, read_context

x = pd.read_stata(DATA,convert_categoricals=False).query('sex=="F"').copy()
mapping=pd.read_csv(HIST/'episodes.csv')[['country','code']].drop_duplicates().set_index('country').code
x['code']=x.country.map(mapping)
ctx={k:read_context(p) for k,p in [('fertility',HIST/'fertility.csv'),('gdp',ECON),('mortality',HIST/'mortality.csv')]}
events=pd.read_csv(OUT/'historical_country_transitions.csv').query('sex=="F" and status=="bounded"')
pairs=[]
for level,prior in [('pri',None),('sec','pri'),('ter','sec')]:
    v=x.pivot(index='year',columns='code',values=level).sort_index()
    for cut in (50,90):
        for case in events.query('level==@level and threshold==@cut').itertuples():
            t=int(case.last_below)
            c=case.code
            record=dict(level=level,cut=cut,case=c,year=t)
            if any(y not in v.index for y in [t-5,t,t+5,t+10]) or v.loc[:t,c].max()>=cut:
                pairs.append(record)
                continue
            l=v.loc[t]
            trend=l-v.loc[t-5]
            observed=v.loc[[t-5,t,t+5,t+10]].notna().all()
            noncross=(v.loc[t+5]<cut)|(v.loc[t+10]<cut)
            ok=observed & noncross & (v.loc[:t].max()<cut) & ((l-l[c]).abs()<=5) & ((trend-trend[c]).abs()<=5)
            scores=((l-l[c])**2+(trend-trend[c])**2)[ok].sort_index().sort_values(kind='stable')
            if len(scores):
                other=scores.index[0]
                record.update(control=other,eligible=len(scores),initial_diff=l[c]-l[other],
                              prior_gain_diff=trend[c]-trend[other])
                for a,code in [('case',c),('control',other)]:
                    if prior:
                        record[a+'_previous_level']=x.loc[(x.code==code)&(x.year==t),prior].iloc[0]
                    for k,s in ctx.items():
                        base=s.get((code,t),np.nan)
                        record[a+'_'+k]=base
                        if k=='fertility':
                            record[a+'_fertility_pre']=base-s.get((code,t-10),np.nan)
                            record[a+'_fertility_post']=s.get((code,t+15),np.nan)-s.get((code,t+5),np.nan)
            pairs.append(record)
d=pd.DataFrame(pairs)
d.to_csv(OUT/'matched_historical_cases.csv',index=False)
res=[]
for (level,cut),g in d.groupby(['level','cut']):
    row=dict(level=level,cut=cut,eligible_events=len(g),pairs=g.control.count(),distinct_controls=g.control.nunique())
    for metric in ['previous_level','fertility','fertility_pre','fertility_post','gdp','mortality']:
        delta=(g['case_'+metric]-g['control_'+metric]).dropna()
        row[metric+'_n']=len(delta)
        row[metric+'_median_difference']=delta.median()
    res.append(row)
pd.DataFrame(res).to_csv(OUT/'matched_historical_summary.csv',index=False)
