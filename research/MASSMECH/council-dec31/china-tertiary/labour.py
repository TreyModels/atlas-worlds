"""Graduation and employment arithmetic. Only public annual estimates."""
from pathlib import Path
import pandas as pd
import numpy as np

root=Path(__file__).resolve().parent
raw=Path.home()/'overnight-research-local'/'massmech-ilo'


def labour_sources():
    series={'participation':'EAP_2WAP_SEX_AGE_RT_A','unemployment':'UNE_2EAP_SEX_AGE_RT_A',
            'employed':'EMP_2WAP_SEX_AGE_RT_A','labour_force':'EAP_2EAP_SEX_AGE_NB_A',
            'unemployed':'UNE_2UNE_SEX_AGE_NB_A','jobs':'EMP_2EMP_SEX_AGE_NB_A'}
    data=[]
    for k,f in series.items():
        v=pd.read_csv(raw/(f+'.csv.gz'))
        x=v[(v.ref_area.isin(['X01','CHN']))&v.sex.eq('SEX_T')&v.classif1.eq('AGE_YTHADULT_Y15-24')]
        data.append(x.pivot(index='time',columns='ref_area',values='obs_value').add_prefix(k+'_'))
    x=pd.concat(data,axis=1)
    x.to_csv(root/'ilo_vintage.csv',float_format='%.8g')
    for k in ['CHN','X01']:
        gap=(x['unemployed_'+k]+x['jobs_'+k]-x['labour_force_'+k]).abs()
        assert gap.max()<.003
    return x


def changes():
    lab=pd.read_csv(root.parent/'youth-global'/'panel.csv.gz').query("code=='CHN'").set_index('year')
    table=pd.read_csv(root/'tertiary.csv').query("province=='总计'").set_index(['year','program'])
    v=table.graduates.unstack('program').fillna(0)
    w=lab[['youth','youth_u','youth_lfp','youth_emp','youth_unemp_count','youth_employed_count']].join(v)
    w['graduate_total']=w.short+w.academic+w.vocational_bachelor
    w['lf']=w.youth*w.youth_lfp/100
    w['employed']=w.lf-w.youth_unemp_count
    w['unemployed']=w.youth_unemp_count
    assert (w.employed-w.youth_employed_count).abs().max()<3000
    w=w.loc[2015:2023].copy()
    w.to_csv(root/'labour.csv',float_format='%.10g')
    labels=['lf','employed','unemployed','short','graduate_total','youth_u','youth_lfp','youth_emp','youth']
    rows=[]
    for a,b in [(2018,2019),(2019,2020),(2020,2021),(2021,2022),(2022,2023),(2021,2023),(2019,2023)]:
        d=w.loc[b,labels]-w.loc[a,labels]
        assert np.isclose(d.unemployed,d.lf-d.employed)
        rows.append(dict(start=a,end=b,**d.to_dict()))
    delta=pd.DataFrame(rows)
    delta.to_csv(root/'labour_change.csv',index=False,float_format='%.10g')
    print(delta.round(2).to_string(index=False))
    # Stock change under assumed overlap, eligibility and time looking for work.
    # Base scenario takes only graduation counts above the 2021 benchmark.
    vintage=labour_sources()

    rows=[]
    for source,u,lf in [('WDI',w.youth_u,w.lf),('ILO',vintage.unemployment_CHN,1000*vintage.labour_force_CHN)]:
        for year in [2022,2023]:
            for scope in ['single_year','all_excess_since_2021']:
                excess=w.loc[year,'short']-w.loc[2021,'short']
                if scope=='all_excess_since_2021':
                    excess=(w.loc[2022:year,'short']-w.loc[2021,'short']).sum()
                for active in [.25,.5,.75,1.]:
                    for share in [.2,.4,.6,1.]:
                        count=excess*active
                        rise=100*(lf[2021]*u[2021]/100+count*share)/(lf[2021]+count)-u[2021]
                        actual=u[year]-u[2021]
                        rows.append(dict(source=source,year=year,scope=scope,additional=excess,
                                         active=active,unemployed=share,change_pp=rise,
                                         observed_pp=actual,relative_pct=100*rise/actual))
    scenario=pd.DataFrame(rows)
    scenario.to_csv(root/'scenario_checks.csv',index=False,float_format='%.8g')
    print(scenario.query('year==2023 and active==.5 and unemployed==.4').round(2).to_string(index=False))
    check=[]
    for start,end in [(2019,2023),(2021,2022),(2022,2023),(2021,2023)]:
        for country in ['CHN','X01']:
            delta=vintage.loc[end]-vintage.loc[start]
            check.append(dict(code=country,start=start,end=end,labour_force=1000*delta['labour_force_'+country],
                              employed=1000*delta['jobs_'+country],unemployed=1000*delta['unemployed_'+country],
                              rate=delta['unemployment_'+country],participation=delta['participation_'+country]))
    pd.DataFrame(check).to_csv(root/'ilo_changes.csv',index=False,float_format='%.8g')


if __name__=='__main__':
    changes()
