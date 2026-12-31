"""Calculate entrant-stock and graduation comparisons using MoE annual statistical tables."""
from pathlib import Path
import pandas as pd
import numpy as np
out=Path(__file__).resolve().parent
a=pd.read_csv(out.parent/'china-progression/harmonized.csv').set_index('year')
b=pd.read_csv(out/'stocks.csv').set_index('year')
prior=pd.read_csv(out/'prior.csv').set_index('year')
counts=['ordinary_entrants','vocational_bulletin','technical_entrants','junior_graduates']
raw=(a[counts]*10000).round().astype(int)
check=pd.read_csv(out/'check2025.csv').set_index('year')
x=pd.concat([pd.concat([prior,raw]).join(b),check])
x['vocational_narrow']=x.vocational_bulletin-x.technical_entrants.where(x.index<=2020,0)
x['vocational_broad']=x.vocational_narrow+x.technical_entrants
for k in ['stock','graduates']:
    x['narrow_'+k]=x['vocational_'+k]-x['technical_'+k].where(x.index<=2020,0)
    x['broad_'+k]=x['narrow_'+k]+x['technical_'+k]
x['narrow_entrants']=x.vocational_narrow
x['broad_entrants']=x.vocational_broad
for level in ['ordinary','narrow','broad']:
    i=x[level+'_entrants']
    s=x[level+'_stock']
    g=x[level+'_graduates']
    x[level+'_three_cohorts']=i.rolling(3).sum()
    x[level+'_residual']=s-x[level+'_three_cohorts']
    x[level+'_stock_to_intake']=s/i
    x[level+'_stock_to_three']=s/x[level+'_three_cohorts']
    x[level+'_graduates_vs_two_year_lag']=100*g/i.shift(2)
    x[level+'_graduates_vs_three_year_lag']=100*g/i.shift(3)
    x[level+'_balance']=s-s.shift(1)-i+g
x['bachelor_per_100_graduates']=100*x.bachelor_direct/x.ordinary_graduates
x['bachelor_per_100_junior_graduates']=100*x.bachelor_direct/x.junior_graduates
x['bachelor_per_100_ordinary_entrants_three_years_earlier']=100*x.bachelor_direct/x.ordinary_entrants.shift(3)
x.to_csv(out/'annual.csv',float_format='%.5f')
rows=[]
for level in ['ordinary','narrow','broad']:
    for start,end in [(2015,2024),(2015,2020),(2018,2024),(2020,2024),(2021,2024),(2024,2025),(2015,2025)]:
        a,b=x.loc[start],x.loc[end]
        s0,s1=a[level+'_stock'],b[level+'_stock']
        i0,i1=a[level+'_three_cohorts'],b[level+'_three_cohorts']
        r0,r1=s0/i0,s1/i1
        expected=(i1-i0)*r0
        actual=s1-s0
        rows.append(dict(level=level,start=start,end=end,stock_gain=actual,three_cohort_gain=i1-i0,unscaled_residual=actual-(i1-i0),
                         fixed_stock_ratio_gain=expected,residual=actual-expected,share_fixed=100*expected/actual if abs(actual)>100000 else np.nan,
                         stock_ratio0=r0,stock_ratio1=r1,graduation_gain=b[level+'_graduates']-a[level+'_graduates']))
r=pd.DataFrame(rows)
r.to_csv(out/'decomposition.csv',index=False,float_format='%.5f')
print(r.query('start==2015 and end==2024').round(2).to_string(index=False))
print(x[['ordinary_entrants','ordinary_stock','ordinary_graduates','bachelor_direct','bachelor_per_100_graduates','ordinary_graduates_vs_two_year_lag']].round(2).to_string())
# Determine what a constant progression benchmark predicts from explicit grade counts.
grid=pd.read_csv(out.parent/'china-provinces/moe.csv')
grade=grid[grid.province.eq('总计')].copy()
grade['fourth_grade']=grade.roll-grade[['first_grade','second_grade','third_grade']].sum(axis=1)
assert grade.loc[grade.stage=='ordinary','fourth_grade'].eq(0).all()
assert grade.loc[(grade.stage=='junior')&(grade.year==2024),'fourth_grade'].iloc[0]==464549
grade.to_csv(out/'grades.csv',index=False)
grade=grade.set_index(['stage','year'])
e=grade.loc['ordinary']
assert e.roll.eq(x.loc[e.index,'ordinary_stock']).all()
assert e.entrants.eq(x.loc[e.index,'ordinary_entrants']).all()
assert e.graduates.eq(x.loc[e.index,'ordinary_graduates']).all()
assert grade.loc['junior'].graduates.eq(x.loc[e.index,'junior_graduates']).all()
rows=[]
for stage,g in grade.groupby('stage'):
    s=g.droplevel('stage').sort_index()
    for g0,g1 in [('first_grade','second_grade'),('second_grade','third_grade'),('first_grade','third_grade')]:
        lag=2 if g0=='first_grade' and g1=='third_grade' else 1
        for y1 in range(2022+lag,2025):
            y0=y1-1
            initial=s.loc[y0-lag,g0]
            later=s.loc[y1-lag,g0]
            actual=s.loc[y1,g1]-s.loc[y0,g1]
            expected=(later-initial)*s.loc[y0,g1]/initial
            rows.append(dict(stage=stage,from_grade=g0,to_grade=g1,start=y0,end=y1,first0=initial,first1=later,
                             rate0=s.loc[y0,g1]/initial,rate1=s.loc[y1,g1]/later,actual=actual,expected=expected,residual=actual-expected))
pd.DataFrame(rows).to_csv(out/'grade_flows.csv',index=False,float_format='%.6f')
# Keep the national school-year counts distinct from population data.
p=pd.read_csv(out.parent/'joint/panel.csv.gz').query("code=='CHN' and stage in ['lower','upper'] and year.between(2015,2024)")
assert p.duration.eq(3).all() and p.loc[p.stage.eq('lower'),'entry'].eq(12).all() and p.loc[p.stage.eq('upper'),'entry'].eq(15).all()
ages=p[['edition','year','stage','entry','duration','age']].copy()
ages.to_csv(out/'nominal_ages.csv',index=False)
p=p.query("edition=='nov'").pivot(index='year',columns='stage',values='age')
p['upper_over_prior_lower']=p.upper/p.lower.shift(3)
p['ordinary_roll_per_100_upper_age']=100*x.ordinary_stock/p.upper
p['junior_graduates_per_100_lower_aged']=100*x.junior_graduates/p.lower
p.to_csv(out/'age_comparison.csv',float_format='%.6f')
# Bachelor admissions and feeder decomposition. Separate academic from vocational after 2020.
a=x.loc[2015:2025]
rows=[]
for y0,y1 in [(2015,2024),(2015,2021),(2021,2024),(2018,2024),(2020,2024),(2024,2025),(2015,2025)]:
    first,last=a.loc[y0],a.loc[y1]
    f0,f1=first.ordinary_graduates,last.ordinary_graduates
    g0,g1=first.bachelor_direct,last.bachelor_direct
    rate0,rate1=g0/f0,g1/f1
    projected=(f1-f0)*rate0
    rows.append(dict(start=y0,end=y1,graduate_growth=100*(f1/f0-1),bachelor_growth=100*(g1/g0-1),ratio0=100*rate0,ratio1=100*rate1,
                     actual=g1-g0,expected_at_old_ratio=projected,residual=g1-g0-projected))
pd.DataFrame(rows).to_csv(out/'bachelor.csv',index=False,float_format='%.6f')
print(pd.DataFrame(rows).round(2).to_string(index=False))
