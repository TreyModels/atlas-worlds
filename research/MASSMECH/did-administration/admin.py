from match import *
from pathlib import Path
import pandas as pd,numpy as np
from scipy.stats import t as student
out=Path('administration')
out.mkdir(exist_ok=True)
raw=Path.home()/'overnight-research-local/massmech-ilo'
def extract(k,ids):
    d=pd.read_csv(raw/(k+'_A.csv.gz'),low_memory=False)
    d=d[d.ref_area.isin(p.code)&d.time.between(1998,2024)&d.sex.eq('SEX_T')&d.obs_status.isna()&d.classif1.isin(ids)&(d.obs_value>=0)]
    return d.rename(columns={'ref_area':'code','time':'year'}).pivot(index=['code','year','source'],columns='classif1',values='obs_value').rename(columns=ids)
def direct():
    m=extract('EMP_2EMP_SEX_OCU_NB',{'OCU_ISCO08_4':'clerical','OCU_ISCO08_TOTAL':'jobs_occ'}).reset_index()
    assert not m.duplicated(['code','year']).any()
    q=p.merge(m.drop(columns='source'),on=['code','year'],how='left',validate='one_to_one')
    p['clerical']=q.clerical
    p['clerical_share']=100*q.clerical/q.jobs_occ
    p['admin_share']=p.public_admin_jobs_share
    p['admin_count']=100*np.log(p.public_admin_jobs.where(p.public_admin_jobs>0))
    p['clerical_count']=100*np.log(p.clerical.where(p.clerical>0))
    p['admin_rate']=p.admin_share*p.employment_rate/10
    p['clerical_rate']=p.clerical_share*p.employment_rate/10
    p['admin_relative']=p.admin_count-p.jobs_log
    p['admin_per_resident']=p.admin_count-p.population
    p['admin_vs_nonfarm']=p.admin_count-p.nonfarm_growth
    p['admin_excess']=p.admin_count-p.education_jobs_log
    p['admin_vs_services']=p.admin_count-p.service_jobs_log
    p['education_share']=p.education_jobs_share
    p['total_public_count']=100*np.log(p.public_admin_jobs+p.education_jobs)
    p['education_count']=p.education_jobs_log
    p['admin_beyond_education']=p.admin_count-p.education_count
    p['nonfarm_jobs_count']=p.nonfarm_growth
    p['admin_thousands']=p.public_admin_jobs
    p['admin_workforce_share']=p.admin_share
    a=extract('EMP_TEMP_SEX_ECO_NB',{'ECO_ISIC4_TOTAL':'workforce','ECO_ISIC4_O':'admin','ECO_ISIC4_P':'education'})
    c=extract('EMP_TEMP_SEX_OCU_NB',{'OCU_ISCO08_TOTAL':'workers','OCU_ISCO08_4':'clerks'})
    b=extract('EMP_TEMP_SEX_INS_NB',{'INS_SECTOR_TOTAL':'employment','INS_SECTOR_PUB':'public'})
    e=extract('EMP_PUBL_SEX_EDU_NB',{'EDU_AGGREGATE_TOTAL':'public_total','EDU_AGGREGATE_INT':'intermediate','EDU_AGGREGATE_ADV':'advanced'})
    obs=pd.concat([a,c,b,e],axis=1)
    obs=obs.reset_index()
    obs=obs[obs.source.str.startswith(('BA:','BB:','BX:'))].copy()
    for num,den,name in [('admin','workforce','admin'),('clerks','workers','clerical'),('public','employment','public'),('education','workforce','education'),('advanced','public_total','advanced_public')]:
        x=obs[num]
        obs[name+'_share']=(100*x/obs[den]).where(x.between(0,obs[den])&obs[den].gt(0))
        obs[name+'_count']=100*np.log(x.where(x>0))
    obs['public_outside_education']=100*np.log((obs.public-obs.education).where(obs.public>obs.education))
    obs.to_csv(out/'survey_jobs.csv.gz',index=False)
    p[['code','year','class','public_admin_jobs','admin_share','clerical','clerical_share','jobs','education_jobs','gdp_pc','population','admin_rate','clerical_rate','employment_rate','wage_share','farm_share']+levels].to_csv(out/'country_year.csv.gz',index=False)
    return obs
obs=direct()
def survey_intervals(h,key):
    a=obs[['code','year','source',key]].dropna().copy()
    v=a.set_index(['code','year','source'])[key]
    for j in [-2,-1,0,1,2]:
        a['obs'+str(j)]=v.reindex(pd.MultiIndex.from_arrays([a.code,a.year+j*h,a.source])).to_numpy()
    a=a.dropna(subset=['obs-1','obs0','obs1','obs2'])
    a=a.sort_values(['code','year','source']).drop_duplicates(['code','year'])
    return a
def dataset(st,h,measure,origin):
    a,at=windows(h)
    a['income']=at('gdp_pc',0)
    a['school']=at(st,0)
    a['education_pre']=at(st,0)-at(st,-1)
    a['income_pre']=at('gdp_pc',0)-at('gdp_pc',-1)
    a['farm0']=at('farm_share',0)
    a['wage0']=at('wage_share',0)
    a['work0']=at('jobs_log',0)
    for j,t in enumerate(['lead','prior','during','after'],start=-2):
        a[st+'_'+t]=at(st,j+1)-at(st,j)
        a['jobs_'+t]=at('jobs_log',j+1)-at('jobs_log',j)
    a=a[support(at,st)].dropna(subset=['income','school','education_pre','income_pre',st+'_during',st+'_after'])
    if origin=='modelled':
        for j,t in enumerate(['lead','prior','during','after'],start=-2):
            a[measure+'_'+t]=(at(measure,j+1)-at(measure,j))[a.index]
        a['start_measure']=at(measure,0)[a.index]
    else:
        b=survey_intervals(h,measure)
        a=a.merge(b,on=['code','year'])
        a['start_measure']=a.obs0
        for j,t in enumerate(['lead','prior','during','after'],start=-2):
            a[measure+'_'+t]=a['obs'+str(j+1)]-a['obs'+str(j)]
    return a.dropna(subset=[measure+'_prior',measure+'_during',measure+'_after'])
def compute():
    rows=[]
    supports=[]
    keep=[]
    for h in [3,5]:
        for st in ['primary_completion','lower_completion','upper_completion','upper_gross','tertiary_gross']:
            for origin,metrics in [('modelled',['admin_count','admin_share','admin_rate','admin_per_resident','admin_vs_nonfarm','admin_vs_services','clerical_count','clerical_share','clerical_rate','education_count','education_share']),('survey',['admin_count','admin_share','public_count','public_share','clerical_count','clerical_share','advanced_public_share'])]:
                for m in metrics:
                    a=dataset(st,h,m,origin)
                    if a.empty:continue
                    for sc,d in subsets(a).items():
                        if sc=='high' or (sc in ['lower_middle','upper_middle'] and st!='upper_completion'):continue
                        for direction in ['jobs first','school first']:
                            z=d.copy()
                            if direction=='jobs first':
                                z['arm']=np.where(z[m+'_during']>0,3,2)
                                y=st
                            else:
                                z['arm']=np.select([z[st+'_during']>= (3 if st.endswith('gross') else 2),z[st+'_during']<=0],[3,2],np.nan)
                                y=m
                            for method in ['levels','trend','labour']:
                                if method!='levels' and (st!='upper_completion' or origin=='survey' or m not in ['admin_count','admin_share','admin_rate','clerical_share','admin_vs_nonfarm']):continue
                                q=z.dropna(subset=['arm'])
                                t=match(q,(3,2),adjust=method)
                                meta=dict(stage=st,horizon=h,sample=sc,origin=origin,measure=m,direction=direction,design='pair',variant=method,arms='32')
                                supports.append(dict(meta,eligible=z.code.nunique(),matched=t.code.nunique() if not t.empty else 0,sets=t['set'].nunique() if not t.empty else 0))
                                if t.empty:continue
                                outrows=analyze(t,(3,2),meta,[y])
                                for row in outrows:
                                    if y==m:row['unit']='log points' if m.endswith(('count','resident','nonfarm','services')) else 'per 1,000 adults' if m.endswith('rate') else 'pp'
                                    row['start_diff']=float((t.start_measure*t.wt*(2*(t.arm==3)-1)).sum())
                                    row['income_pct_gap']=100*np.expm1(row['income_gap']/100)
                                rows+=outrows
                                if st=='upper_completion' and h==3 and method=='levels' and sc in ['low','middle','all'] and direction=='jobs first':
                                    keep.append(t[['code','year','set','arm','wt','income','school','start_measure',m+'_during',st+'_prior',st+'_after']].rename(columns={m+'_during':'job_change',st+'_prior':'before',st+'_after':'after'}).assign(**meta))
            print(h,st,flush=True)
    r=pd.DataFrame(rows)
    pvals=r.change_p.fillna(1).to_numpy()
    ix=np.argsort(pvals)
    r['holm']=np.minimum(1,np.maximum.accumulate(pvals[ix]*np.arange(len(ix),0,-1)))[np.argsort(ix)]
    r['by']=false_discovery_control(pvals,method='by')
    r.to_csv(out/'admin_tests.csv',index=False)
    pd.DataFrame(supports).to_csv(out/'support.csv',index=False)
    pd.concat(keep).to_csv(out/'matches.csv.gz',index=False)
    print(len(r),r.change_p.count(),sum(r.holm<.05),flush=True)
if __name__=='__main__':compute()
