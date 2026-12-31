from pathlib import Path
import numpy as np,pandas as pd
from scipy.stats import t as student, false_discovery_control
R=Path('/Users/treymenefee/code/atlas-wt-massmech-dec30/research/MASSMECH')
p=pd.read_csv('econ.csv.gz',low_memory=False).sort_values(['code','year']).reset_index(drop=True)
assert p.groupby('code').year.diff().dropna().eq(1).all()
income=pd.read_csv('income.csv').set_index('iso_code').income_group
p['class']=p.code.map(income)
p['lmic']=p['class'].isin(['Low income countries','Lower middle income countries','Upper middle income countries'])
p['low']=p['class'].eq('Low income countries')
stages=['primary','lower','upper','tertiary']
struct=pd.read_csv('structure.csv')
for st in stages[:3]:
    q=struct[struct.stage==st].set_index(['code','year']).reindex(pd.MultiIndex.from_frame(p[['code','year']]))
    p[st+'_entry']=q.entry.to_numpy()
    p[st+'_years']=q.duration.to_numpy()
p['all_completion']=p[['primary_completion','lower_completion','upper_completion']].mean(axis=1,skipna=False)
p['all_gross']=p[['primary_gross','lower_gross','upper_gross','tertiary_gross']].mean(axis=1,skipna=False)
p['secondary_completion']=(p.lower_completion+p.upper_completion)/2
p['secondary_gross']=(p.lower_gross+p.upper_gross)/2
p['farm_share']=p.farm_jobs_share
p['employee_share']=p.employees_share
p['real_gdp_pc']=p.gdp_pc
p['wage_share']=p.wage_emp
p['urban_share']=p.urban
p['net_job_rate']=p.jobs_per_1000_working_age
p['nonfarm_rate']=p.nonfarm_jobs_per_1000_working_age
p['farm_rate']=p.farm_jobs_per_1000_working_age
p['wage_rate']=p.wage_jobs_est_per_working_age
p['paid_rate']=p.wage_jobs_per_1000_working_age
p['urban_growth']=p.urban_population_log
p['rural_growth']=p.rural_population_log
p['employment_growth']=p.jobs_log
p['wage_growth']=p.wage_jobs_est_log
p['nonfarm_growth']=p.nonfarm_jobs_log
p['farm_growth']=p.farm_jobs_log
p['employment_growth_pc']=p.jobs_per_resident
p['wage_growth_pc']=p.employee_per_resident
p['nonfarm_growth_pc']=p.nonfarm_per_resident
p['formal_jobs_log']=np.nan
p['formal_share']=np.nan
p['real_monthly_pay']=np.nan
p['real_hourly_pay']=np.nan
p['formal_rate']=np.nan
p['observed_employees_share']=np.nan
p['observed_farm_share']=np.nan
p['observed_jobs_log']=np.nan
p['observed_employees_log']=np.nan
p['observed_farm_log']=np.nan
p['observed_nonfarm_log']=np.nan
main=['employment_growth','wage_growth','nonfarm_growth','farm_growth','net_job_rate','wage_rate','nonfarm_rate','farm_rate','wage_share','farm_share','urban_share','employment_rate','unemployment','productivity','formal_share','formal_jobs_log','real_monthly_pay']
other=['employment_growth_pc','nonfarm_growth_pc','wage_growth_pc','employees_log','employees_share','paid_rate','self_employed_log','self_employed_share','employers_log','employers_share','own_account_log','own_account_share','family_workers_log','family_workers_share','industry_jobs_log','industry_jobs_share','service_jobs_log','service_jobs_share','manufacturing_jobs_log','manufacturing_jobs_share','public_admin_jobs_log','public_admin_jobs_share','education_jobs_log','education_jobs_share','high_skill_jobs_log','high_skill_jobs_share','low_skill_jobs_log','low_skill_jobs_share','middle_skill_jobs_log','middle_skill_jobs_share','youth_jobs_log','adult_jobs_log','youth_employment_rate','adult_employment_rate','youth_unemployment','labour_force_rate','working_age_log','population','urban_growth','rural_growth','gdp_pc','total_gdp_log','tax_share','production_tax_pc_log','consumption_pc','fertility','electricity','dpt','labour_productivity_log','nonfarm_share','real_hourly_pay','observed_employees_share','observed_farm_share','observed_jobs_log','observed_employees_log','observed_farm_log','observed_nonfarm_log','formal_rate','primary_premium','secondary_premium','tertiary_premium','primary_budget','secondary_budget','tertiary_budget','primary_teachers','lower_teachers','upper_teachers','tertiary_teachers','primary_pupils','lower_pupils','upper_pupils','tertiary_pupils','primary_completion','lower_completion','upper_completion','primary_gross','lower_gross','upper_gross','tertiary_gross','household_gdp','upper_prime_paid','upper_prime_informal','upper_real_pay','upper_skilled']
observed=['formal_share','formal_jobs_log','formal_rate','real_monthly_pay','real_hourly_pay','observed_employees_share','observed_farm_share','observed_jobs_log','observed_employees_log','observed_farm_log','observed_nonfarm_log']
logs={'employment_growth','wage_growth','nonfarm_growth','farm_growth','employment_growth_pc','nonfarm_growth_pc','wage_growth_pc','productivity','population','urban_growth','rural_growth','gdp_pc','consumption_pc','real_monthly_pay','real_hourly_pay','upper_real_pay','primary_premium','secondary_premium','tertiary_premium'}
def unit(y):
    if y in logs or y.endswith(('_log','_budget','_pupils','_teachers')):return 'log points'
    if y in ['net_job_rate','wage_rate','paid_rate','farm_rate','nonfarm_rate','formal_rate']:return 'per 1,000 adults'
    if y=='fertility':return 'births'
    return 'pp'
# 00 neither, 01 schooling only, 10 growth only, 11 both.
names=['neither','school_only','growth_only','both']
contrasts={'school_when_growing':np.array([0,0,-1,1]),'school_when_flat':np.array([-1,1,0,0]),'growth_with_school':np.array([0,-1,0,1]),'growth_without_school':np.array([-1,0,1,0]),'both_vs_neither':np.array([-1,0,0,1]),'interaction':np.array([1,-1,-1,1])}
def windows(h):
    a=p[['code','region','year','lmic','low','class']].copy()
    g=p.groupby('code')
    cache={}
    def at(k,j):
        key=(k,j)
        if key not in cache:cache[key]=g[k].shift(-j*h).to_numpy()
        return cache[key]
    return a,at
def group(at,econ,school,rule):
    g=at(econ,1)-at(econ,0)
    s=at(school,1)-at(school,0)
    gt=0
    st=3 if school.endswith('gross') else 2
    if rule=='strict':gt=100*np.log(1.05);st=5
    if rule=='any':st=0
    if rule=='strong':gt=100*np.log(1.10);st=5
    if rule=='positive':st=3
    if rule=='decline':gt=0
    e=np.where(g>gt,1,np.where(g<=0,0,np.nan))
    if rule=='decline':e=np.where(g>0,1,np.where(g<0,0,np.nan))
    m=np.where(s>=st,1,np.where(s<=0,0,np.nan)) if st else np.where(s>0,1,np.where(s<=0,0,np.nan))
    if rule=='flat':m=np.where(s>=3,1,np.where(abs(s)<1,0,np.nan))
    if rule=='low_base':m=np.where(at(school,0)<80,m,np.nan)
    if rule=='above_base':m=np.where(at(school,0)>=80,m,np.nan)
    if rule=='same_level':m=np.where(at(school,0)<95,m,np.nan)
    return 2*e+m
def support(at,school):
    st=school.split('_')[0]
    levels=[st] if st in stages[:3] else ['lower','upper'] if st=='secondary' else stages[:3] if st=='all' else []
    good=np.ones(len(p),bool)
    for level in levels:
        for k in ['entry','years']:
            vals=[at(level+'_'+k,j) for j in [-1,0,1,2]]
            good&=np.isfinite(vals[0])&np.all(np.array(vals)==vals[0],axis=0)
    return good
def fit(z,metadata,mode='year',keep=False):
    z=z.dropna(subset=['arm','prior','during','after']).copy()
    if z.empty:return []
    if mode=='region':z=z.dropna(subset=['region'])
    key=['year','region'] if mode=='region' else ['year']
    if mode=='bin':z['bin']=z.year//5;key=['bin']
    if mode=='single':z=z.sort_values('year').drop_duplicates('code')
    z=z[z.groupby(key).arm.transform('nunique')==4].copy()
    if z.empty:return []
    z['arm']=z.arm.astype(int)
    counts=z.groupby('arm').code.nunique().reindex(range(4),fill_value=0)
    if counts.min()<5:return []
    # Common calendar weights based on the least frequent group in each period.
    z['cell']=z.groupby(key).ngroup()
    z['n']=z.groupby(['cell','arm']).code.transform('size')
    z['min']=z.groupby('cell').n.transform('min')
    z['wt']=z['min']/z.n
    z['wt']=z.wt/z.groupby('arm').wt.transform('sum')
    if mode=='country':
        # Rake to equal country weights within each arm and common calendar weights.
        target=z.groupby(['cell','arm']).wt.sum()
        for _ in range(15):
            z['wt']/=z.groupby(['arm','code']).wt.transform('sum')*z.arm.map(counts)
            z['wt']*=z.set_index(['cell','arm']).index.map(target)/z.groupby(['cell','arm']).wt.transform('sum')
    z['prior_gap']=z.prior
    z['during_gap']=z.during
    z['after_gap']=z.after
    z['change']=z.after-z.prior
    z['during_change']=z.during-z.prior
    z['post_change']=z.after-z.during
    columns=['prior','during','after','change','during_change','post_change']
    if 'early' in z and z.early.notna().all():
        z['placebo']=z.prior-z.early
        columns+=['early','placebo']
    avg=z[columns].multiply(z.wt,axis=0).groupby(z.arm).sum()
    n=z.code.nunique()
    out=[]
    for contrast,v in contrasts.items():
        g=dict(metadata,mode=mode,contrast=contrast,periods=len(z),countries=n,years=z.year.nunique(),min_arm=int(counts.min()))
        for n0,k in enumerate(names):
            g[k+'_countries']=int(counts[n0])
            g[k+'_periods']=int((z.arm==n0).sum())
            for c in columns:g[k+'_'+c]=avg.loc[n0,c]
        for c in columns:g[c]=float(v@avg[c].to_numpy())
        for term in ['change','during_change','post_change','prior','after','placebo']:
            if term not in columns:continue
            centered=z[term]-z.arm.map(avg[term])
            scores=(centered*z.wt*z.arm.map(dict(enumerate(v)))).groupby(z.code).sum()
            se=np.sqrt((scores**2).sum()*n/(n-1))
            if counts.min()>=8 and se>1e-10:
                df=int(counts.min()-1)
                critical=student.ppf(.975,df)
                g[term+'_lo']=g[term]-critical*se
                g[term+'_hi']=g[term]+critical*se
                g[term+'_p']=2*student.sf(abs(g[term]/se),df)
        out.append(g)
    if keep:
        cases.append(z[['code','year','arm','prior','during','after','wt']].assign(**metadata))
    return out
cases=[]
def make(h,school,econ='gdp_pc',rule='base',sample='all',outcomes=None,mode='year',lead=False,retain=False):
    a,at=windows(h)
    a['arm']=group(at,econ,school,rule)
    good=support(at,school)
    if sample=='LMIC':good&=a.lmic
    if sample=='low':good&=a.low
    if sample=='middle':good&=a['class'].isin(['Upper middle income countries','Lower middle income countries'])
    if sample=='high':good&=a['class'].eq('High income countries')
    good&=np.isfinite(a.arm)
    if lead:good&=np.isfinite(at(econ,-2))
    a=a[good].copy()
    z=[]
    for y in outcomes or main:
        if y in (school,econ):continue
        m=dict(horizon=h,school=school,economy=econ,rule=rule,sample=sample,outcome=y,unit=unit(y),lead_sample=lead)
        if y in observed:
            q=observed_intervals(y,h,lead)
            b=a.merge(q,on=['code','year'],how='inner')
            if b.empty:continue
        else:
            b=a.copy()
            for label,j in [('prior',-1),('during',0),('after',1)]:
                b[label]=(at(y,j+1)-at(y,j))[good]
            if lead:b['early']=(at(y,-1)-at(y,-2))[good]
            if y in ['primary_gross','lower_gross','upper_gross','primary_teachers','lower_teachers','upper_teachers','primary_pupils','lower_pupils','upper_pupils']:
                b=b[support(at,y)[good]]
        z+=fit(b,m,mode,retain)
    return z
from functools import lru_cache
surveys=pd.read_csv('observed.csv.gz',low_memory=False)
@lru_cache(maxsize=None)
def observed_intervals(y,h,lead):
    obs=surveys.copy()
    obs=obs[['code','source','year',y]].dropna()
    if y=='formal_rate':return pd.DataFrame(columns=['code','year','prior','during','after'])
    obs=obs.sort_values(['code','source','year'])
    s=obs.set_index(['code','source','year'])[y]
    def val(lag):
        return s.reindex(pd.MultiIndex.from_arrays([obs.code,obs.source,obs.year+lag*h])).to_numpy()
    obs['prior']=val(0)-val(-1)
    obs['during']=val(1)-val(0)
    obs['after']=val(2)-val(1)
    if lead:obs['early']=val(-1)-val(-2)
    return obs.dropna().sort_values('source').drop_duplicates(['code','year'])
def corrected(d):
    from scipy.stats import false_discovery_control
    for k in ['change','during_change','post_change','prior','after','placebo']:
        col=k+'_p'
        if col not in d:continue
        v=d[col].fillna(1).to_numpy()
        rank=np.argsort(v)
        h=np.minimum(1,np.maximum.accumulate(v[rank]*np.arange(len(v),0,-1)))
        d[k+'_holm']=h[np.argsort(rank)]
        d[k+'_by']=false_discovery_control(v,method='by')
    return d
if __name__=='__main__':
    results=[]
    schools=['primary_completion','lower_completion','upper_completion','tertiary_gross','primary_gross','lower_gross','upper_gross','secondary_completion','all_completion']
    for h in [3,5]:
        for s in schools:
            print(h,s,flush=True)
            results+=make(h,s,outcomes=[x for x in main+other if x!='formal_rate'],retain=h==3 and s in ['primary_completion','lower_completion','upper_completion','tertiary_gross'])
            for subset in ['LMIC','low','middle','high']:
                results+=make(h,s,sample=subset,outcomes=main)
            results+=make(h,s,lead=True,outcomes=main)
            for mode in ['region','country','single']:
                results+=make(h,s,outcomes=main,mode=mode)
            for rule in ['strict','any','flat','low_base','same_level']:
                results+=make(h,s,rule=rule,outcomes=main)
    d=corrected(pd.DataFrame(results))
    d.to_csv('results.csv.gz',index=False)
    pd.concat(cases).to_csv('cases.csv.gz',index=False)
    print('results',len(d),d.change_p.count(),sum(d.change_holm<.05),flush=True)
