"""Audit historical claims on sex-specific source tags while keeping the original case dates."""
from pathlib import Path
import sys
import numpy as np
import pandas as pd
import pymupdf

out=Path(__file__).resolve().parent
root=out.parent.parent;raw=Path(sys.argv[1])
old=pd.read_csv(root/'global-history-dec26/historical_cells.csv')
membership=pd.read_csv(root/'global-history-dec26/historical_membership.csv')
orig=pd.read_stata(raw/'education-onset/history/LeeLee_v1.dta',convert_categoricals=False)
tokens=[]
with pymupdf.open(raw/'global-history-dec26/enroll_source.pdf') as doc:
    for page in doc:
        words=page.get_text('words',sort=True)
        for d in (w for w in words if 100<w[0]<125 and w[4].isdigit() and len(w[4])==4 and 1820<=int(w[4])<=2010):
            line=sorted((w for w in words if abs(w[1]-d[1])<1),key=lambda w:w[0])
            country=' '.join(w[4] for w in line if w[0]<d[0]-.5)
            for sex,cols in [('MF',[133,195,256]),('F',[300,379,445])]:
                for level,start in zip(['pri','sec','ter'],cols):
                    src=[w[4] for w in line if abs(w[0]-start)<1]
                    assert len(src)<=1
                    tokens.append((country,int(d[4]),sex,level,src[0] if src else 'blank'))
cells=pd.DataFrame(tokens,columns=['country','year','sex','level','source'])
cells['named']=~cells.source.isin(['blank','Estab.'])
hist=orig.merge(membership,on='country').melt(id_vars=['country','code','year','region','sex'],value_vars=['pri','sec','ter'],var_name='level',value_name='value')
hist=hist.merge(cells,on=['country','sex','year','level'],validate='one_to_one')
verify=hist.query("sex=='MF'").merge(old,left_on=['code','year','level'],right_on=['code','year','stage'])
assert len(verify)==111*39*3 and (verify.named_x==verify.named_y).all()
for label,frame in [('published',hist),('named',hist[hist.named])]:
    reg=frame.groupby(['sex','year','region','level']).agg(systems=('code','nunique'),median=('value','median')).reset_index()
    world=frame.groupby(['sex','year','level']).agg(systems=('code','nunique'),median=('value','median')).reset_index().assign(region='World')
    pd.concat([reg,world]).to_csv(out/f'history_geography_{label}.csv',index=False)
events=pd.read_csv(root/'comparative-transitions-dec26/historical_country_transitions.csv').query("status=='bounded' and sex in ['MF','F']")
lookup=hist.set_index(['sex','code','level','year'])
er=[]
for r in events.itertuples():
    years=[int(r.last_below),int(r.first_above),int(r.confirmed)]
    def named(level,y):return bool(lookup.at[(r.sex,r.code,level,y),'named'])
    prior={'sec':'pri','ter':'sec'}.get(r.level)
    er.append(dict(sex=r.sex,code=r.code,level=r.level,threshold=r.threshold,year=years[1],pre1990=years[1]<1990,
                   named3=all(named(r.level,y) for y in years),prior_named=named(prior,years[0]) if prior else False,
                   prior_at_last_below=r.previous_level_at_last_below))
pd.DataFrame(er).to_csv(out/'history_crossings.csv',index=False)
rows=[]
for sex,file in [('MF','all_sex_cases.csv'),('F','threshold_cases.csv')]:
    orig_cases=pd.read_csv(out.parent/file)
    for r in orig_cases.itertuples():
        def covered(code):
            return all(lookup.at[(sex,code,r.level,r.year+offset),'named'] for offset in [-5,0,5,10]) and lookup.at[(sex,code,{'sec':'pri','ter':'sec'}[r.level],r.year),'named']
        rows.append(dict(sex=sex,level=r.level,cap=r.cap,comparison=r.comparison,case=r.case,control=r.nearest_code,year=r.year,
                        case_named=covered(r.case),control_named=covered(r.nearest_code),difference=r.nearest))
pd.DataFrame(rows).to_csv(out/'history_matches.csv',index=False)
# Rebuild both matching estimators. Keep the published historical risk set and
# event dates but require a named source for every local matching endpoint.
rematched=[]
for sex in ['MF','F']:
    src=hist[hist.sex.eq(sex)]
    regions=membership.set_index('code').region
    for level,previous in [('sec','pri'),('ter','sec')]:
        def matrix(stage,field):
            return src[src.level.eq(stage)].pivot(index='year',columns='code',values=field)
        v=matrix(level,'value');p=matrix(previous,'value')
        n=matrix(level,'named');pn=matrix(previous,'named')
        for ev in events.query('sex==@sex and level==@level and threshold==50').itertuples():
            t=int(ev.last_below);code=ev.code;years=[t-5,t,t+5,t+10]
            if not set(years)<=set(v.index) or v.loc[:t,code].max()>=50:continue
            supported=n.loc[years].all() & pn.loc[t]
            if not supported[code]:continue
            allowed=supported & v.loc[:t].max().lt(50) & v.loc[[t+5,t+10]].min().lt(50)
            a=v.loc[t]-v.loc[t,code];b=v.loc[t]-v.loc[t-5];b=b-b[code]
            for cap in [3,5,10]:
                for comparison in ['global','same region']:
                    keep=allowed & a.abs().le(cap) & b.abs().le(cap)
                    if comparison=='same region':keep &= regions.eq(regions[code])
                    d=(a*a+b*b)[keep].sort_index().sort_values(kind='stable')
                    if d.empty:continue
                    diff=p.loc[t,code]-p.loc[t,d.index]
                    rematched.append(dict(sex=sex,level=level,year=t,case=code,cap=cap,comparison=comparison,
                                          nearest_code=d.index[0],eligible=len(d),nearest=diff.iloc[0],all_mean=diff.mean()))
pd.DataFrame(rematched).to_csv(out/'history_rematched.csv',index=False)
