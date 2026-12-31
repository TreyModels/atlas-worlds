"""Comparable shifts since 2019, with coverage and alternative endpoints."""
from pathlib import Path
import pandas as pd
import numpy as np

root=Path(__file__).resolve().parent
country=pd.read_csv(root/'panel.csv.gz')[['code','income_group','region']].drop_duplicates('code')
wdi=pd.read_csv(root/'wdi.csv.gz').merge(country,on='code')
signals=['youth_u','youth_emp','youth_lfp','tertiary_gross','all_u','gdp']
deltas=[]
summary=[]
for start,end in [(2010,2019),(2015,2019),(2019,2023),(2019,2024),(2019,2025)]:
    a,b=[wdi[wdi.year.eq(y)].set_index('code') for y in [start,end]]
    d=(b[signals]-a[signals]).join(a[['income_group','region']])
    d['start']=start
    d['end']=end
    d['relative_u']=d.youth_u-d.all_u
    d['unemployment_per_population']=(b.youth_lfp-b.youth_emp)-(a.youth_lfp-a.youth_emp)
    d['gdp_pct']=100*np.log(b.gdp/a.gdp)
    d['matched']=d.youth_u.notna() & d.tertiary_gross.notna()
    deltas.append(d)
    for key,x in [('all',d),('upper_middle',d[d.income_group.eq('Upper middle income countries')])]:
        for sample,s in [('unemployment',x.dropna(subset=['youth_u'])),('joint',x[x.matched])]:
            c=s.loc['CHN']
            for field in ['youth_u','youth_emp','tertiary_gross','relative_u','unemployment_per_population','gdp_pct']:
                v=s[field].dropna()
                summary.append(dict(start=start,end=end,group=key,sample=sample,metric=field,china=c[field],
                                    countries=len(v),rank_high=1+v.gt(c[field]).sum(),median=v.median(),
                                    both_as_high=(s.youth_u.ge(c.youth_u)&s.tertiary_gross.ge(c.tertiary_gross)).sum(),
                                    higher_u_and_tertiary_growth=(s.youth_u.gt(0)&s.tertiary_gross.gt(0)).sum()))
results=pd.DataFrame(summary)
results.to_csv(root/'joint_ranks.csv',index=False,float_format='%.8g')
pd.concat(deltas).to_csv(root/'joint_changes.csv',float_format='%.8g')
print(results.query("start==2019 and group=='all' and metric in ['youth_u','tertiary_gross'] and sample=='joint'").round(2).to_string(index=False))
print(results.query("start==2019 and group=='all' and metric=='youth_u' and sample=='unemployment'").round(2).to_string(index=False))
