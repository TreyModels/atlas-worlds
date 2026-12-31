"""Does broadening job scarcity beyond active job search change the schooling comparison?"""
import hashlib
from pathlib import Path
import numpy as np
import pandas as pd
import timing
from timing import root,fit,sample,adjust
raw=Path.home()/'overnight-research-local'/'massmech-ilo'
series={'LU2':'LUU_2LU2','underemployed':'EMP_2TRU','LU3':'LUU_XLU3','LU4':'LUU_XLU4',
        'informal':'EMP_NIFL','NEET':'EIP_NEET','unemployment':'UNE_DEAP','active':'EAP_DWAP'}
status=['AGE_YTHADULT_Y15-24','AGE_YTHBANDS_Y15-24']


def prepare():
    source=[]
    inputs={}
    for key,prefix in series.items():
        name=prefix+'_SEX_AGE_RT_A'
        f=raw/(name+'.csv.gz')
        source.append(dict(name=key,sha256=hashlib.sha256(f.read_bytes()).hexdigest(),
                           url='https://rplumber.ilo.org/data/indicator/?id='+name))
        x=pd.read_csv(f,low_memory=False)
        # R marks modelled estimates of restricted reliability, not missing values.
        allowed=x.obs_status.isna()|x.obs_status.eq('R') if key in ['LU2','underemployed'] else x.obs_status.isna()
        x=x[x.sex.eq('SEX_T')&x.classif1.isin(status)&allowed&x.ref_area.isin(timing.panel.code)]
        x=x.rename(columns={'ref_area':'code','time':'year'})
        x=x[x.obs_value.between(0,100)]
        index=['code','source','year']
        x=x.drop_duplicates(index+['obs_value']).drop_duplicates(index,keep=False)
        inputs[key]=x.set_index(index).obs_value
    pd.DataFrame(source).to_csv(root/'slack_sources.csv',index=False)
    d=pd.DataFrame(inputs).reset_index()
    d.to_csv(root/'slack_data.csv.gz',index=False,compression={'method':'gzip','mtime':0})
    return d


def run():
    d=prepare()
    p=timing.panel.copy()
    observed=timing.observed.copy()
    out=[]
    for metric in ['LU2','underemployed','LU3','LU4','informal','NEET']:
        if metric in ['LU2','underemployed']:
            s=d.dropna(subset=[metric]).drop_duplicates(['code','year'],keep=False)
            s=s[['code','year',metric]]
            direct=pd.read_csv(root/'direct.csv.gz').rename(columns={'youth_u':'direct_youth'})
            q=p.merge(direct[['code','year','direct_youth']],on=['code','year'],how='left').merge(s,on=['code','year'],how='left')
            q['youth_u']=q.direct_youth
            q['reported_u']=q[metric]
            timing.panel=q
            source=False
        else:
            s=d.dropna(subset=[metric,'unemployment']).drop_duplicates(['code','year'],keep=False).copy()
            timing.observed=s.rename(columns={'unemployment':'young','active':'adult'})[['code','year','source','young','adult']]
            timing.panel=p.merge(s[['code','year','source',metric]].drop_duplicates(['code','year'],keep=False).drop(columns='source'),
                                 on=['code','year'],how='left')
            timing.panel['reported_u']=timing.panel[metric]
            source=True
        timing.windows.cache_clear()
        for gap in [0,1]:
            x=timing.windows(3,gap,source)
            for school in timing.core:
                for direction in ['forward','reverse']:
                    a,f=sample(x,school,'reported_u',direction=direction)
                    b,g=sample(x,school,'youth_u',direction=direction)
                    both=a[['code','year']].merge(b[['code','year']],on=['code','year'],how='inner')
                    for label,v,fac in [(metric,a,f),('unemployment',b,g)]:
                        z=v.merge(both,on=['code','year'],how='inner')
                        r=fit(z,fac)
                        if r is not None:
                            out.append(dict(metric=metric,signal=label,school=school,direction=direction,gap=gap,**r))
    timing.panel=p
    timing.observed=observed
    timing.windows.cache_clear()
    x=pd.DataFrame(out)
    x['holm']=np.nan
    for direction in ['forward','reverse']:
        ids=x.query("direction==@direction and metric==signal").index
        x.loc[ids,'holm']=adjust(x.loc[ids].copy()).holm
    x.to_csv(root/'slack_results.csv',index=False,float_format='%.8g')
    print(x.query("metric==signal and gap==0")[['metric','school','direction','countries','windows','estimate','low','high','holm']].round(3).to_string(index=False))
    print(d.query("code=='CHN' and year in [2019,2020,2021,2022,2023,2024]")[['code','year','source','LU2','underemployed']].dropna().round(2).to_string(index=False))


if __name__=='__main__':
    run()
