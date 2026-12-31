"""Recover the 28 histories and link the graduation and age-specific labour data."""
from pathlib import Path
import sys,zipfile
import pandas as pd
import numpy as np
root=Path(__file__).resolve().parent
sys.path.insert(0,str(root.parent/'youth-triad'))
from triad import history,base,economy
raw=Path.home()/'overnight-research-local'
def inputs():
    archive=raw/'astra-inputs'/'OPRI-202602.zip'
    with zipfile.ZipFile(archive) as z:
        d=pd.read_csv(z.open('OPRI_DATA_NATIONAL.csv'),low_memory=False)
        d=d[d.INDICATOR_ID.eq('GGR.6T7') & d.COUNTRY_ID.ne('USA')].copy()
        d.rename(columns={'COUNTRY_ID':'code','YEAR':'year','VALUE':'degree_rate','QUALIFIER':'flag'})[['code','year','degree_rate','flag']].to_csv(root/'degree.csv',index=False)
    fields=['POP_3WAP','EAP_3EAP','UNE_3UNE']
    stacked=[]
    for item in fields:
        z=pd.read_csv(raw/'massmech-ilo'/(item+'_SEX_AGE_EDU_NB_A.csv.gz'),low_memory=False)
        z=z[z.sex.eq('SEX_T') & z.ref_area.ne('USA') & z.classif1.isin(['AGE_YTHBANDS_Y20-24','AGE_YTHBANDS_Y25-29']) & z.classif2.isin(['EDU_AGGREGATE_TOTAL','EDU_AGGREGATE_LTB','EDU_AGGREGATE_BAS','EDU_AGGREGATE_INT','EDU_AGGREGATE_ADV']) & z.obs_status.isna()]
        z=z.rename(columns={'ref_area':'code','time':'year','classif1':'age','classif2':'edu','obs_value':item})
        z['age']=z.age.str[-5:]
        z['edu']=z.edu.str.split('_').str[-1]
        stacked.append(z.set_index(['code','year','source','age','edu'])[item])
    a=pd.concat(stacked,axis=1).reset_index()
    a.to_csv(root/'attainment.csv.gz',index=False,compression={'method':'gzip','mtime':0})
def histories():
    x=history(h=4)
    x=x[x.year.eq(2019)&x.during_GDP.gt(0)&x.during_adult_jobs.lt(0)].dropna(subset=['during_youth','during_upper','during_college']).copy()
    assert len(x)==28
    d=pd.read_csv(root/'degree.csv').set_index(['code','year'])
    for y in [2019,2023]:
        ind=pd.MultiIndex.from_arrays([x.code,[y]*len(x)])
        x['degree'+str(y)]=d.degree_rate.reindex(ind).to_numpy()
        x['flag'+str(y)]=d.flag.reindex(ind).to_numpy()
        v=economy.reindex(ind)
        for col in ['wage_emp','farm_jobs_share','public_admin_jobs_share','employees_share','high_skill_jobs_share']:
            x[col+str(y)]=v[col].to_numpy()
        x['wage_density'+str(y)]=v.wage_jobs_per_1000_working_age.to_numpy()/10
        x['payroll_density'+str(y)]=v.wage_jobs_est_per_working_age.to_numpy()/10
        x['jobs'+str(y)]=v.jobs.to_numpy()
        x['paid'+str(y)]=v.employees.to_numpy()
    for col in ['degree','wage_emp','farm_jobs_share','public_admin_jobs_share','employees_share','high_skill_jobs_share','wage_density','payroll_density','jobs','paid']:
        x[col]=x[col+'2023']-x[col+'2019']
    x['completion']=x.during_upper_completion
    x['completion_proxy']=100*np.log(x.m_upper_completion/x.b_upper_completion)+x.during_upper_age_log
    return x
if __name__=='__main__':
    if '--rebuild' in sys.argv:inputs()
    x=histories()
    print(x[['code','degree','completion','completion_proxy','during_youth','wage_emp','payroll_density','employees_share','wage_density']].round(2).to_string(index=False))
    a=pd.read_csv(root/'attainment.csv.gz')
    print(a[a.code.isin(x.code)&a.year.isin([2019,2023])].groupby(['age','edu']).count().iloc[:,0])
    print(a[a.code.isin(x.code)&a.year.isin([2019,2023])&a.edu.eq('ADV')].groupby(['age','code']).year.nunique().unstack(0).T.to_string())
