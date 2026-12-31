"""Annual survey counts in thousands, matched by age, country, source and year."""
import hashlib
from pathlib import Path
import pandas as pd
import numpy as np

root=Path(__file__).resolve().parent
raw=Path.home()/'overnight-research-local'/'massmech-ilo'
codes=['15-19','20-24','25-29','15-29']
metrics={'population':'POP_3WAP','lf':'EAP_3EAP','jobs':'EMP_3EMP','unemployed':'UNE_3UNE'}
survey_key=['code','source','year','age']


def build():
    eligible=pd.read_csv(root.parent/'youth-global'/'panel.csv.gz',usecols=['code']).code.unique()
    inputs=[]
    series=[]
    for item,name in metrics.items():
        path=raw/(name+'_SEX_AGE_STU_NB_A.csv.gz')
        inputs.append(dict(file=path.name,sha256=hashlib.sha256(path.read_bytes()).hexdigest(),
                           url='https://rplumber.ilo.org/data/indicator/?id='+path.name.split('.')[0]))
        d=pd.read_csv(path)
        d=d[d.sex.eq('SEX_T')&d.ref_area.isin(eligible)&d.obs_status.isna()&d.time.between(1991,2024)]
        d=d.rename(columns={'ref_area':'code','time':'year'})
        d['age']=d.classif1.str.replace('AGE_YTHBANDS_Y','',regex=False)
        d['status']=d.classif2.str.replace('STU_EDU_','',regex=False)
        d=d[d.age.isin(codes) & d.status.isin(['TOTAL','YES','NO']) & d.obs_value.ge(0)]
        idx=survey_key+['status']
        d=d.drop_duplicates(idx+['obs_value']).drop_duplicates(idx,keep=False)
        series.append(d.pivot(index=survey_key,columns='status',values='obs_value').add_prefix(item+'_'))
    pd.DataFrame(inputs).to_csv(root/'sources.csv',index=False)
    x=pd.concat(series,axis=1)
    x=x.dropna()
    x=x[x[['lf_YES','lf_NO','population_YES','population_NO']].gt(0).all(axis=1)]
    print('all before checks',len(x))
    for m in metrics:
        x=x[(x[m+'_TOTAL']-x[m+'_NO']-x[m+'_YES']).abs().le(.003)]
    for status in ['YES','NO','TOTAL']:
        x=x[(x['lf_'+status]-x['unemployed_'+status]-x['jobs_'+status]).abs().le(.003)]
        x=x[x['lf_'+status].le(x['population_'+status]+.003)]
    broad=x.loc[x.index.get_level_values('age').isin(['15-19','20-24'])].copy()
    group=broad.groupby(survey_key[:3])
    combined=group.sum().loc[group.size().eq(2)].assign(age='15-24').set_index('age',append=True)
    x=pd.concat([x,combined]).sort_index().reset_index()
    x.to_csv(root/'counts.csv.gz',index=False,compression={'method':'gzip','mtime':0})
    print(x.groupby('age').agg({'code':'nunique','year':['min','max','size']}))
    print(x[x.code.eq('CHN')][['year','source','age']].to_string(index=False))
    return x


def rates(x):
    d=x.copy()
    for status in ['NO','YES','TOTAL']:
        d['u_'+status]=100*d['unemployed_'+status]/d['lf_'+status]
        d['active_'+status]=100*d['lf_'+status]/d['population_'+status]
        d['employed_'+status]=100*d['jobs_'+status]/d['population_'+status]
        d['without_work_'+status]=100*d['unemployed_'+status]/d['population_'+status]
    d['student_share']=100*d.population_YES/d.population_TOTAL
    d['student_lf_share']=100*d.lf_YES/d.lf_TOTAL
    d['student_unemployed_share']=100*d.unemployed_YES/d.unemployed_TOTAL.replace(0,np.nan)
    d['rate_difference']=d.u_TOTAL-d.u_NO
    d['rate_gap']=d.u_YES-d.u_NO
    d['composition']=d.rate_gap*d.student_lf_share/100
    assert (d.rate_difference-d.composition).abs().max()<.05
    d.to_csv(root/'rates.csv.gz',index=False,compression={'method':'gzip','mtime':0})
    return d


if __name__=='__main__':
    d=rates(build())
    print(d.groupby('age')[['u_TOTAL','u_NO','u_YES','student_share','student_lf_share','rate_difference']].median().round(2).to_string())
