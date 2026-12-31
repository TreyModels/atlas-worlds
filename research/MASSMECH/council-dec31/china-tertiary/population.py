"""Compare changes in counts with changes in the size of the population."""
from pathlib import Path
import pandas as pd

root = Path(__file__).resolve().parent
world = pd.read_csv(root/'ilo_vintage.csv').set_index('time')
wdi = pd.read_csv(root/'labour.csv').set_index('year')
inputs = [('China','WDI',wdi.youth,wdi.employed,wdi.unemployed)]
for code,region in [('CHN','China'),('X01','World')]:
    age = 100000*world['labour_force_'+code]/world['participation_'+code]
    inputs.append((region,'ILOSTAT',age,1000*world['jobs_'+code],1000*world['unemployed_'+code]))

rows = []
for area,source,pop,employed,unemployed in inputs:
    lf = employed+unemployed
    for first,last in [(2019,2023),(2021,2023)]:
        d = dict(area=area,source=source,first=first,last=last)
        for label,count in [('employed',employed),('unemployed',unemployed),('outside',pop-lf)]:
            a,b = count.loc[first],count.loc[last]
            p,q = pop.loc[first],pop.loc[last]
            d[label] = b-a
            d[label+'_share'] = 100*(b/q-a/p)
            d[label+'_age'] = (q-p)*(a/p+b/q)/2
            d[label+'_rate'] = (q+p)*(b/q-a/p)/2
            assert abs(d[label+'_age']+d[label+'_rate']-d[label]) < 0.01
        d['population'] = q-p
        d['lf_change'] = lf.loc[last]-lf.loc[first]
        d['unemployment_change'] = 100*(unemployed.loc[last]/lf.loc[last]-unemployed.loc[first]/lf.loc[first])
        d['unemployment_at_initial_lf'] = 100*d['unemployed']/lf.loc[first]
        d['lf_effect'] = d['unemployment_change']-d['unemployment_at_initial_lf']
        rows.append(d)

out = pd.DataFrame(rows)
out.to_csv(root/'population.csv',index=False,float_format='%.9g')
print(out.round(2).to_string(index=False))
school = pd.read_csv(root.parent/'youth-global'/'panel.csv.gz').query("code=='CHN'").set_index('year')
r = school.loc[[2019,2023],['tertiary_uis_roll','tertiary_age','tertiary_uis']].copy()
r['fixed_age_ratio'] = 100*r.tertiary_uis_roll/r.tertiary_age.iloc[0]
r['fixed_roll_ratio'] = 100*r.tertiary_uis_roll.iloc[0]/r.tertiary_age
assert (100*r.tertiary_uis_roll/r.tertiary_age-r.tertiary_uis).abs().max()<.01
r.to_csv(root/'school_population.csv',float_format='%.9g')
print(r.round(3).to_string())
