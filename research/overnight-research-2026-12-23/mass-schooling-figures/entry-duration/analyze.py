"""Compare upper-secondary entry, repeat enrolment and finishing in the fixed 18 and 11."""
from pathlib import Path
import numpy as np
import pandas as pd

out = Path(__file__).resolve().parent
def load(name):
    return pd.read_csv(out/(name+'.csv'))
def save(rows,name):
    pd.DataFrame(rows).to_csv(out/(name+'.csv'),index=False,float_format='%.10g')

uis=load('uis_input')
roster=uis[['code','system','expanded']].drop_duplicates().set_index('code')
assert len(roster)==29 and roster.expanded.sum()==18
periods=[]

def change(code,metric,s,start=None,end=None,note=''):
    s=s.dropna().sort_index()
    if s.empty: return
    start=s.index.min() if start is None else start
    end=s.index.max() if end is None else end
    if start>=end or start not in s or end not in s: return
    periods.append(dict(code=code,expanded=roster.at[code,'expanded'],metric=metric,start=start,end=end,
                        initial=s[start],final=s[end],change=s[end]-s[start],note=note))

for code,g in uis.groupby('code'):
    for k in ['roll','upper_completion']:
        change(code,'UIS '+k,g.set_index('year')[k],2000,2019)

for code,g in load('grad_input').groupby('code'):
    change(code,'registered graduates',g.set_index('year').admin_grad,note=g.source.iloc[0])

for code,g in load('repeat_input').groupby('code'):
    a=g.pivot(index='year',columns='measure',values='count')
    if 'RPTR' not in a or 'ENRL' not in a: continue
    a=a.dropna(); assert (a.RPTR<=a.ENRL).all()
    for k,s in [('repeat share',100*a.RPTR/a.ENRL),('repeaters',a.RPTR),('non-repeaters',a.ENRL-a.RPTR),('general initial roll',a.ENRL)]:
        change(code,k,s,note='initial general upper secondary only')

for (code,family),g in load('survey_input').groupby(['code','survey']):
    assert not g.year.duplicated().any()
    for k in ['transition','completion']:
        change(code,'WIDE matched survey '+k,g.set_index('year')[k],g.year.min(),g.year.max(),family)

eu=load('eu_input')
direct=[]
for (code,classification),g in eu.groupby(['code','classification']):
    g=g.set_index('year').sort_index()
    if not g.entry.notna().any(): continue
    g=g.join(uis[uis.code==code].set_index('year').upper_years)
    flags=g[['roll_flag','entry_flag']].fillna('').astype(str).agg(' '.join,axis=1)
    for y,row in g.dropna(subset=['entry','roll']).iterrows():
        duration=row.upper_years
        if not (duration>=1 and duration==int(duration)): continue
        years=np.arange(y-int(duration)+1,y+1)
        intake=g.entry.reindex(years)
        total=intake.sum(min_count=len(years))
        direct.append(dict(code=code,classification=classification,year=y,roll=row['roll'],entry=row.entry,
                           other_enrolled=row['roll']-row.entry,expected_intake_sum=total,
                           roll_per_expected_intake=row['roll']/total if total>0 else np.nan,
                           annual_flag=flags[y].strip(),intake_block_flags=' '.join(flags.reindex(years).fillna('')).strip(),
                           fraction_counted_as_new=row.entry/row['roll']))
    both=g[['entry','roll']].dropna()
    if len(both)<2: continue
    for k,s in [('entry',both.entry),('other enrolled',both['roll']-both.entry),('roll',both['roll'])]:
        change(code,'Eurostat '+k,s,note=classification)
direct=pd.DataFrame(direct)
direct['quality_note']=''
direct.loc[direct.code.eq('SRB'),'quality_note']='Reported new entrants nearly equal the entire roll. See source audit.'
direct.loc[direct.annual_flag.fillna('').str.contains('b'),'quality_note']='Break in the published series.'
direct.loc[direct.annual_flag.fillna('').str.contains('d'),'quality_note']='Source marks a difference of definition.'
save(direct,'admissions_stock')
for (code,classification),g in direct.groupby(['code','classification']):
    change(code,'roll per expected intake',g.set_index('year').roll_per_expected_intake,note=classification)
save(periods,'period_changes')

# The six mutually exclusive attainment groups span ages 20+. Later data also list
# subcategories of post-secondary: adding those to the aggregate double counts people.
cats=['No Education','Incomplete Primary','Primary','Lower Secondary','Upper Secondary','Post Secondary']
raw=load('cohort_input')
raw=raw[raw.education.isin(cats)]
assert not raw.duplicated(['code','age','year','sex','education']).any()
bounds=[]
for (code,age),g in raw.groupby(['code','age']):
    agg=g.pivot(index='year',columns=['education','sex'],values='epop').dropna()
    if len(agg.columns)!=12 or 2020 not in agg.index: continue
    def groups(year):
        v=agg.loc[year].groupby(level='education').sum()
        return v[['Upper Secondary','Post Secondary']].sum(),v['Lower Secondary'],v.sum()
    for y0,y1 in [(2005,2020),(2000,2020),(2005,2015)]:
        if not {y0,y1}.issubset(agg.index):continue
        u0,l0,n0=groups(y0); u1,l1,n1=groups(y1)
        # Counts in thousands, rounded to 0.1 by sex and education.
        # Four later cells in the lower bound, six earlier cells in the upper bound.
        lb=u1-u0-l0; ub=u1+l1-u0
        # Worst case for a share: numerator rounded down, complement rounded up (and vice versa).
        def pct(num,den,ncells,sign):
            a=max(0,num+sign*.05*ncells)
            b=max(0,den-num-sign*.05*(12-ncells))
            return 100*a/(a+b)
        bounds.append(dict(code=code,expanded=roster.at[code,'expanded'],age=age,start=y0,end=y1,
            early_upper=u0,early_lower_only=l0,early_population=n0,late_upper=u1,late_lower_only=l1,late_population=n1,
            change_low_thousands=lb,change_high_thousands=ub,low_after_rounding=lb-.5,high_after_rounding=ub+.5,
            change_low_pp=100*(u1/n1-(u0+l0)/n0),change_high_pp=100*((u1+l1)/n1-u0/n0),
            low_pp_after_rounding=pct(u1,n1,4,-1)-pct(u0+l0,n0,6,1),
            high_pp_after_rounding=pct(u1+l1,n1,6,1)-pct(u0,n0,4,-1)))
b=pd.DataFrame(bounds)
# Sensitivity: move each of the two boundary shares against the result by 2 points.
# Applying the full shift, even near 0 or 100, makes this a conservative check.
slack=.02*(b.early_population+b.late_population)
b['low_thousands_2pp_stress']=b.low_after_rounding-slack
b['high_thousands_2pp_stress']=b.high_after_rounding+slack
save(b,'entry_bounds')
main=b.query("age=='20--24' and start==2005 and end==2020").set_index('code')
changes=pd.DataFrame(periods)
card=roster.join(main[['change_low_thousands','change_high_thousands','change_low_pp','change_high_pp','low_after_rounding','high_after_rounding','low_thousands_2pp_stress','high_thousands_2pp_stress']])
card['entry_count_evidence']=np.select([card.low_after_rounding.gt(0),card.high_after_rounding.lt(0),card.low_after_rounding.notna()],
                                      ['increase required','decrease required','either direction possible'],default='no paired estimate')
for metric,label in [('upper_completion','completion_change_pp'),('roll','pupil_change')]:
    z=changes[changes.metric.eq('UIS '+metric)].set_index('code')
    card[label]=z.change
for metric,label in [('WIDE matched survey transition','transition_change_pp'),('repeat share','general_repeat_change_pp'),
                     ('registered graduates','graduate_count_change')]:
    z=changes[changes.metric.eq(metric)].set_index('code')
    if z.index.duplicated().any(): raise ValueError('Multiple survey families need separate reporting')
    card=card.join(z[['start','end','change']].rename(columns={'start':label+'_from','end':label+'_to','change':label}))
card=card.join(load('followed_cohorts').sort_values('Nplus2_reference_year').drop_duplicates('code',keep='last').set_index('code'))
card['later_finishes_per100_entrants']=card.finished_by_two_years_later_pct-card.finished_by_normal_end_pct
card['has_registered_entrants']=card.index.isin(direct.code)
card.drop(columns=['low_after_rounding','high_after_rounding']).sort_values(['expanded','system'],ascending=[False,True]).to_csv(out/'scorecard.csv',float_format='%.6g')
