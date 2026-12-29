"""Archived aggregate endpoints. Run from any directory with Python, pandas and numpy."""
from pathlib import Path
from hashlib import sha256
from itertools import product
import numpy as np
import pandas as pd
D=Path(__file__).resolve().parent
assert sha256((D/'PROTOCOL.md').read_bytes()).hexdigest()==(D/'PROTOCOL.sha256').read_text().split()[0]
z=pd.read_csv(D/'series.csv.gz',low_memory=False).sort_values(['stage','code','year'])
assert z.groupby(['stage','code']).year.apply(lambda a: list(a)==list(range(1970,2025))).all()
z['roll']=z['roll'].where(z['roll']>0)
z['ger']=100*z['roll']/z.age.where(z.age>0)
z['notes']=z.notes.fillna('')
z['pay_flag']=''
group=z.groupby(['stage','code'])
lags={i:group.shift(-i) for i in (1,2,3,4,5,6,9,14,29)}
lags[0]=z
rules={'main':(1.10,1.05,[0,4,5]),'strict':(1.10,1.05,list(range(7))),'full_reversal':(1.05,1.,[0,4,5])}
records=[]; tables=[]
def save(x,name):
    x.to_csv(D/(name+'.csv'),index=False,float_format='%.10g')
for (rule,(peak,back,dates)),indicator in product(rules.items(),['government','household','pay']):
    base=z[indicator]
    known=base.gt(0)
    for i in dates:
        known &= lags[i][indicator].gt(0)
        if indicator=='pay':
            known &= lags[i].source.eq(z.source)&lags[i].notes.eq(z.notes)
    ratio=lambda i: lags[i][indicator]/base
    cond=known&(ratio(4)>=peak)&(ratio(5)<=back)
    if rule=='strict':
        cond &= (ratio(1)>1)&(ratio(2)>1)&(ratio(3)>1)&(ratio(6)<=back)
    before=z[cond]
    ix=before.drop_duplicates(['code','stage'],keep='first').index
    first=z.loc[ix,['code','stage','year']].rename(columns={'year':'base_year'}).copy()
    first['rule']=rule; first['indicator']=indicator
    first['source']=z.loc[ix,'source'] if indicator=='pay' else ''
    first['flagged_indicator']=pd.concat([lags[i].loc[ix,indicator+'_flag'].notna() for i in dates],axis=1).any(axis=1)
    for j in (0,1,2,3,4,5,6):
        val=lags[j].loc[ix,indicator]
        if indicator=='pay':
            val=val.where(lags[j].source.eq(z.source)&lags[j].notes.eq(z.notes))
        first[f'indicator_y{j}']=val
    for h in [5,10,25]:
        end=h+4
        out=first.copy()
        out['horizon']=h
        out['calendar_eligible']=out.base_year+end<=2024
        out['indicator_last']=lags[end].loc[ix,indicator].where(lags[end][indicator]>0)
        if indicator=='pay':
            out['indicator_last']=out.indicator_last.where(lags[end].source.eq(z.source)&lags[end].notes.eq(z.notes))
        out['still_low']=out.indicator_last.le(back*out.indicator_y0).where(out.indicator_last.notna())
        for var in ['ger','roll']:
            for j in (0,4,5,end):
                out[var+('_last' if j==end else '_y'+str(j))]=lags[j].loc[ix,var]
        out['flagged_school']=pd.concat([lags[j].loc[ix,f].notna() for j in (0,4,5,end) for f in ['roll_flag','age_flag']],axis=1).any(axis=1)
        for var in ['ger','roll']:
            start,high,last,low=(out[var+s] for s in ['_y0','_y4','_last','_y5'])
            out[var+'_result']=np.select([~out.calendar_eligible,start.isna()|high.isna()|last.isna(),high<=start,last>high,last>start],
                ['too_recent','missing','no_initial_gain','further_gain','still_above_base'],'back_to_base_or_below')
            out[var+'_change']=last-high
            out[var+'_after_reversal']=last-low
        records.append(out)
        for stage in sorted(z.stage.unique()):
            a=out[out.stage.eq(stage)]
            b=a[a.calendar_eligible]
            row=dict(rule=rule,indicator=indicator,stage=stage,horizon=h,systems_with_indicator=z[known&z.stage.eq(stage)].code.nunique(),
                     all_events=len(before[before.stage.eq(stage)]),first_episodes=len(a),calendar=len(b))
            for var in ['ger','roll']:
                r=b[var+'_result']
                matched=b[~r.isin(['no_initial_gain','missing'])]
                observed=b[r.ne('missing')]
                v=matched[var+'_result'].eq('further_gain')
                still=matched.still_low.eq(True)
                known_after=matched[var+'_after_reversal'].notna()
                # Incomplete outcomes are allowed only when the known endpoints do not rule out two rises.
                lo,hi,last=(b[var+s] for s in ['_y0','_y4','_last'])
                possible=~((lo>=hi)|(hi>=last)|(lo>=last))
                results=dict(observed=len(observed),initial_gain=len(matched),further_gain=int(v.sum()),
                    partial=int((r=='still_above_base').sum()),lost=int((r=='back_to_base_or_below').sum()),
                    min_both_gains=int(v.sum()),max_both_gains=int(possible.sum()),
                    reversal_known=int(known_after.sum()),above_reversal=int((matched[var+'_after_reversal']>0).sum()),
                    indicator_known=int(matched.still_low.notna().sum()),still_low=int(still.sum()),further_when_low=int((still&v).sum()))
                assert results['further_gain']+results['partial']+results['lost']==len(matched)
                assert results['min_both_gains']<=results['max_both_gains']<=len(b)
                row.update({var+'_'+key:value for key,value in results.items()})
            row['both_measures_two_gains']=int((b.ger_result.eq('further_gain') & b.roll_result.eq('further_gain')).sum())
            tables.append(row)
save(pd.concat(records,ignore_index=True),'episodes')
save(pd.DataFrame(tables),'counts')
survey=pd.read_csv(D/'survey_changes.csv')
frames=[]
for lag in [0,5]:
    x=survey.assign(lag=lag)
    for e in ['start','end']:
        x['year']=x[e]-lag
        x=x.merge(z[['code','stage','year','ger']],on=['code','stage','year'],how='left',validate='1:1').rename(columns={'ger':'ger_'+e}).drop(columns='year')
    x['ger_status']=np.select([x.ger_start.isna()|x.ger_end.isna(),x.ger_end>x.ger_start],['missing','rise'],'flat_or_fall')
    p=x.poorer_change_pp>0; r=x.richer_change_pp>0
    x['completion_rise']=np.select([p&r,p,r],['both','poorer_only','richer_only'],'neither')
    frames.append(x)
a=pd.concat(frames,ignore_index=True)
save(a,'survey_comparison')
counts=pd.crosstab([a.stage,a.lag,a.ger_status],a.completion_rise).reindex(columns=['both','poorer_only','richer_only','neither'],fill_value=0)
assert counts.sum(axis=1).groupby(level=[0,1]).sum().eq(33).all()
save(counts.reset_index(),'survey_counts')
print('Rebuilt episodes, observed and missing counts and WIDE comparison.')
