"""Use female minus male changes within the same country, avoiding cross-country level comparisons."""
from pathlib import Path
import numpy as np
import pandas as pd
from timing import fit,adjust,panel,root

raw=Path.home()/'overnight-research-local'/'massmech-ilo'


def observed():
    f=pd.read_csv(raw/'UNE_DEAP_SEX_AGE_RT_A.csv.gz',low_memory=False)
    x=f[f.sex.isin(['SEX_F','SEX_M'])&f.classif1.eq('AGE_YTHADULT_Y15-24')&f.obs_status.isna()
        &f.ref_area.isin(panel.code)&f.obs_value.between(0,100)].copy()
    x=x.rename(columns={'ref_area':'code','time':'year'})
    idx=['code','year','source','sex']
    x=x.drop_duplicates(idx+['obs_value']).drop_duplicates(idx,keep=False)
    z=x.pivot(index=idx[:3],columns='sex',values='obs_value').dropna().reset_index()
    z.to_csv(root/'gender_observed.csv.gz',index=False,compression={'method':'gzip','mtime':0})
    return z


def prepare():
    school=pd.read_csv(root/'gender.csv.gz')
    for name in ['upper','tertiary','lower','primary']:
        for sex in ['f','m']:
            key=name+'_'+sex
            school[key]=school[key].where(school[key].between(1,175))
        school[name]=school[name+'_f']-school[name+'_m']
    school['upper_roll']=100*np.log(school.upper_roll_f.where(school.upper_roll_f.gt(0))/
                                   school.upper_roll_m.where(school.upper_roll_m.gt(0)))
    d=panel.merge(school,on=['code','year'],how='left')
    d['unemployment']=d.women_u-d.men_u
    d['average_u']=(d.women_u+d.men_u)/2
    survey=d.merge(observed(),on=['code','year'])
    survey['unemployment']=survey.SEX_F-survey.SEX_M
    survey['average_u']=(survey.SEX_F+survey.SEX_M)/2
    return d,survey


def test(z,school,source,direction,gap,group,check='main'):
    index=['code','year']+(['source'] if source=='survey' else [])
    cols=[school,'unemployment','average_u','gdp_log','youth_log']
    c=z.set_index(index)[['region','income_group']]
    for name,lag in [('prior',-6),('base',-3),('now',0),('start',gap),('end',3+gap)]:
        x=z[index+cols].copy()
        x.year-=lag
        c=c.join(x.set_index(index).add_suffix('_'+name))
    c=c.reset_index()
    if group=='LMIC':c=c[c.income_group.ne('High income countries')]
    if check=='before_2020':c=c[c.year.le(2016)]
    if check=='not_china':c=c[c.code.ne('CHN')]
    for v in cols:
        c['d_'+v]=c[v+'_now']-c[v+'_base']
        c['f_'+v]=c[v+'_end']-c[v+'_start']
        c['p_'+v]=c[v+'_base']-c[v+'_prior']
    controls=[school+'_base','unemployment_base','average_u_base','d_average_u','d_gdp_log','d_youth_log']
    if check=='trends':controls+=['p_'+school,'p_unemployment']
    if check=='basic':controls=[school+'_base','unemployment_base']
    c=c.dropna(subset=controls+['d_'+school,'f_'+school,'d_unemployment','f_unemployment','region'])
    c=c.drop_duplicates(['code','year'],keep=False)
    c=c[c.groupby('code').code.transform('size').ge(2)].copy()
    if direction=='forward':
        c['response']=c['f_'+school]
        c['predictor']=c.d_unemployment/5
    else:
        c['response']=c.f_unemployment
        c['predictor']=c['d_'+school]/5
    r=fit(c,controls)
    if r:
        return dict(school=school,source=source,direction=direction,gap=gap,group=group,check=check,**r)


def run():
    d,s=prepare()
    rows=[]
    for school in ['upper','tertiary','lower','primary','upper_roll']:
        for source,z in [('WDI',d),('survey',s)]:
            for direction in ['forward','reverse']:
                for gap in [0,1]:
                    for group in ['all','LMIC']:
                        rows.append(test(z,school,source,direction,gap,group))
                    if gap==0:
                        for check in ['before_2020','not_china','trends','basic']:
                            rows.append(test(z,school,source,direction,gap,'all',check))
    a=pd.DataFrame([r for r in rows if r])
    index=a.query("school in ['upper','tertiary'] and gap==0 and group=='all' and check=='main'").index
    a['holm']=np.nan
    a.loc[index,'holm']=adjust(a.loc[index].copy()).holm
    a.to_csv(root/'gender_results.csv',index=False,float_format='%.8g')
    print(a.query("school in ['upper','tertiary'] and group=='all' and check=='main'")[['school','source','direction','gap','countries','windows','estimate','low','high','holm']].round(3).to_string(index=False))
    print(d.query("code=='CHN' and year in [2015,2019,2020,2021,2022,2023]")[['year','women_u','men_u','unemployment','upper','tertiary']].round(2).to_string(index=False))


if __name__=='__main__':
    run()
