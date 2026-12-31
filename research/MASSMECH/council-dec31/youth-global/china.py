"""The Chinese youth series on the same ILO basis as global comparisons."""
from pathlib import Path
import numpy as np
import pandas as pd

root=Path(__file__).resolve().parent
wdi=pd.read_csv(root/'wdi.csv.gz')
p=pd.read_csv(root/'panel.csv.gz')
keep=['youth_u','youth_lfp','youth_emp','all_u','tertiary_gross','women_u','men_u']


def compare():
    d=wdi[wdi.code.isin(['WLD','CHN','LIC','LMC','UMC','HIC'])].copy()
    d['unemployed_pop']=d.youth_lfp-d.youth_emp
    d['implied_u']=100*d.unemployed_pop/d.youth_lfp
    d['not_in_labour_force']=100-d.youth_lfp
    d['out_of_work']=100-d.youth_emp
    d['relative_to_all']=d.youth_u-d.all_u
    d=d[['year','code',*keep,'unemployed_pop','implied_u','not_in_labour_force','out_of_work','relative_to_all']]
    d=d.merge(p[['code','year','upper_gross','upper_completion','youth','adult_u']],on=['code','year'],how='left')
    d.to_csv(root/'world_china.csv',index=False,float_format='%.8g')
    rows=[]
    for code in ['WLD','CHN','LIC','LMC','UMC','HIC']:
        x=d[d.code.eq(code)].set_index('year')
        for start,end in [(2000,2019),(2010,2019),(2019,2023),(2019,2025),(2020,2025),(2023,2025)]:
            a,b=x.loc[start],x.loc[end]
            change=b.drop('code')-a.drop('code')
            c=change.to_dict()
            from_joblessness=change.implied_u * (a.youth_lfp+b.youth_lfp)/200
            from_participation=-change.youth_lfp*(1-(a.implied_u+b.implied_u)/200)
            assert abs(change.out_of_work-from_joblessness-from_participation)<.005
            rows.append(dict(code=code,start=start,end=end,**c,
                             nonemployment_from_unemployment=from_joblessness,
                             nonemployment_from_participation=from_participation))
    q=pd.DataFrame(rows)
    q.to_csv(root/'world_changes.csv',index=False,float_format='%.8g')
    print(q.query("start==2019 and end==2025")[['code','youth_u','youth_lfp','youth_emp','unemployed_pop',
                                      'tertiary_gross','nonemployment_from_unemployment','nonemployment_from_participation']].round(2).to_string(index=False))
    print(d.query("code in ['WLD','CHN'] and year in [2000,2010,2019,2020,2021,2022,2023,2024,2025]")[['year','code','youth_u','youth_lfp','youth_emp','unemployed_pop','tertiary_gross']].round(2).to_string(index=False))


def peers():
    x=p[['code','year','region','income_group','gdp','youth_u','youth_lfp','youth_emp',
         'tertiary_gross','upper_gross','upper_completion','adult_u','youth_unemp_pop']].copy()
    a,b=[x[x.year.eq(y)].set_index('code').drop(columns='year') for y in [2019,2023]]
    d=a.join(b,lsuffix='_19',rsuffix='_23')
    for item in ['youth_u','youth_lfp','youth_emp','tertiary_gross','upper_gross','upper_completion','adult_u','youth_unemp_pop']:
        d[item+'_delta']=d[item+'_23']-d[item+'_19']
    d['growth']=100*np.log(d.gdp_23/d.gdp_19)
    d['u_excess_change']=d.youth_u_delta-d.adult_u_delta
    fields=['youth_u_delta','youth_lfp_delta','youth_emp_delta','tertiary_gross_delta',
            'upper_gross_delta','upper_completion_delta','u_excess_change','youth_unemp_pop_delta','growth']
    d=d.dropna(subset=['youth_u_delta','tertiary_gross_delta','upper_gross_delta','growth'])
    d.to_csv(root/'countries_2019_2023.csv',float_format='%.8g')
    out=[]
    for name,f in [('all',d),('middle',d[d.income_group_19.str.contains('middle')]),
                 ('upper_middle',d[d.income_group_19.eq('Upper middle income countries')]),
                 ('east_asia',d[d.region_19.eq('East Asia & Pacific')])]:
        for col in fields:
            s=f[col].dropna()
            if 'CHN' not in s:continue
            out.append(dict(group=name,outcome=col,n=len(s),china=s.loc['CHN'],median=s.median(),
                        pct_rank=100*(s.lt(s.loc['CHN']).sum()+.5*s.eq(s.loc['CHN']).sum())/len(s)))
    print(pd.DataFrame(out).query("group in ['all','upper_middle']").round(3).to_string(index=False))
    pd.DataFrame(out).to_csv(root/'china_peers.csv',index=False,float_format='%.8g')


if __name__=='__main__':
    compare()
    peers()
