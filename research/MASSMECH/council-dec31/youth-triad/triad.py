"""Compare the direction and timing of economic, schooling and labour changes."""
from pathlib import Path
import numpy as np
import pandas as pd
from scipy.stats import t
import sys

root=Path(__file__).resolve().parent
sys.path.insert(0,str(root.parent/'youth-global'))
from timing import panel,within,adjust
repo=root.parent.parent
keys=['code','year']
economy=pd.read_csv(repo/'did-economy/econ.csv.gz',low_memory=False)
economy=economy.set_index(keys)
base=panel.set_index(keys).copy()
base['adult_jobs']=economy.adult_employment_rate
base['adult_pop']=100*np.log(base.adult_count.where(base.adult_count>0))
base['GDP']=base.gdp_log
base['upper']=base.upper_gross
base['college']=base.tertiary_gross
base['youth']=base.youth_u
base['adult']=base.adult_u
base['participation']=base.youth_lfp
base['employed']=base.youth_emp
base['jobless']=base.youth_unemp_pop
base['gap_u']=base.youth_excess
base['income']=base.income_group
base['urban']=economy.urban
base['payroll']=economy.employees_share
base['farm']=economy.farm_jobs_share
base['admin']=economy.public_admin_jobs_share
base['skilled']=economy.high_skill_jobs_share
base['industry']=economy.industry_jobs_share
base['service']=economy.service_jobs_share
base['manufacturing']=economy.manufacturing_jobs_share
base['productivity']=economy.labour_productivity_log
base['wage_rate']=economy.wage_jobs_per_1000_working_age/10
survey=pd.read_csv(repo/'did-economy/observed.csv.gz').drop_duplicates(keys,keep=False).set_index(keys)
base['formal']=survey.formal_share
base['pay']=survey.real_monthly_pay
base['observed_source']=survey.source
base['observed_wage']=survey.observed_employees_share.where(survey.observed_employees_share.between(0,100))
base['observed_farm']=survey.observed_farm_share.where(survey.observed_farm_share.between(0,100))
base['observed_jobs']=survey.observed_jobs_log
base['wage']=economy.wage_emp
core=['GDP','adult_jobs','upper','college','youth','adult']
sizes=['youth_log','upper_age_log','tertiary_age_log','adult_pop']
measures=['participation','employed','jobless','gap_u','upper_net','upper_completion','neet','upper_logroll','tertiary_logroll']
extra=['urban','payroll','farm','admin','skilled','industry','service','manufacturing','productivity','wage_rate','formal','pay','observed_wage','observed_farm','observed_jobs','wage']
assert 'USA' not in base.index.get_level_values(0)

def history(h=3,gap=0,observed=False,direct=False):
    s=base.copy()
    if direct:
        hdata=pd.read_csv(root.parent/'youth-global/direct.csv.gz').set_index(keys)
        s['adult_jobs']=hdata.adult_emp
        s['adult']=hdata.adult_u
        s['youth']=hdata.youth_u
        s['participation']=hdata.youth_lfp
        s['employed']=hdata.youth_emp
        s['jobless']=s.participation-s.employed
        s['gap_u']=s.youth-s.adult
    if observed:
        r=pd.read_csv(root.parent/'youth-global/age_series.csv.gz').drop_duplicates(keys,keep=False).set_index(keys)
        s['adult_jobs']=r.emp_adult
        s['adult']=r.u_adult
        s['youth']=r.u_15_24
        s['participation']=r.lf_15_24
        s['employed']=r.emp_15_24
        s['jobless']=r.lf_15_24-r.emp_15_24
        s['gap_u']=s.youth-s.adult
        s['survey']=r.source
    fields=core+sizes+measures+extra+['observed_source']+(['survey'] if observed else [])
    x=s[['region','income','fold']].copy()
    for label,k in [('p',-h),('b',0),('m',h),('s',h+gap),('e',2*h+gap)]:
        shifted=s[fields].reset_index()
        shifted.year-=k
        x=x.join(shifted.set_index(keys).add_prefix(label+'_'))
    x=x.reset_index()
    changes={}
    for name,t1,t0 in [('prior','b','p'),('during','m','b'),('later','e','s')]:
        for field in core+sizes+measures+extra:
            changes[name+'_'+field]=x[t1+'_'+field]-x[t0+'_'+field]
    x=pd.concat([x,pd.DataFrame(changes)],axis=1)
    if observed:
        x=x[x.b_survey.eq(x.m_survey)&x.b_survey.eq(x.s_survey)&x.b_survey.eq(x.e_survey)]
    return x

def estimate(x,terms,outcomes,controls,check='main'):
    fields=terms+outcomes+controls
    z=x.dropna(subset=fields+['region']).copy()
    z=z[z.groupby('code').code.transform('size')>=2]
    if z.code.nunique()<12 or len(z)<50:return []
    a,w,groups=within(z,z[fields].to_numpy(float),check)
    k=len(terms)
    X=np.column_stack([a[:,:k],a[:,k+len(outcomes):]])*np.sqrt(w[:,None])
    Y=a[:,k:k+len(outcomes)]*np.sqrt(w[:,None])
    if np.linalg.matrix_rank(X)<X.shape[1]:return []
    inverse=np.linalg.pinv(X)
    coefficients=inverse@Y
    residual=Y-X@coefficients
    n=len(z)
    g=z.code.nunique()
    df=n-g-len(np.unique(groups[1]))+1-X.shape[1]
    if df<=0:return []
    result=[]
    for j,term in enumerate(terms):
        for i,outcome in enumerate(outcomes):
            score=np.bincount(groups[0],weights=inverse[j]*residual[:,i])
            se=np.sqrt(score@score*g/(g-1)*(n-1)/df)
            value=coefficients[j,i]
            margin=t.ppf(.975,g-1)*se
            result.append(dict(term=term,outcome=outcome,countries=g,windows=n,estimate=value,
                               low=value-margin,high=value+margin,p=2*t.sf(abs(value/se),g-1)))
    return result

def system(x,scope,when,prior=False):
    controls=['b_'+f for f in core+sizes]+['during_'+f for f in sizes]
    if prior:controls+=['prior_'+f for f in core]
    inputs=['during_'+f for f in core]
    outcomes=[when+'_'+f for f in core]
    required=inputs+outcomes+controls
    if when=='during':required+=['later_'+f for f in core]
    x=x.dropna(subset=required)
    rows=[]
    for i,y in enumerate(outcomes):
        terms=inputs[:i]+inputs[i+1:]
        for result in estimate(x,terms,[y],controls,'region_year' if scope=='region_year' else 'main'):
            rows.append(dict(scope=scope,timing=when,**result))
    return rows

def run():
    x=history()
    rows=[]
    for scope,z in [('all',x),('LMIC',x[x.income.ne('High income countries')]),
                    ('pre2020',x[x.year<=2013]),('no_china',x[x.code.ne('CHN')]),
                    ('region_year',x),('prior',x),('spaced',x[x.year.mod(6).eq(0)]),
                    ('gap',history(gap=1)),('direct',history(direct=True)),('survey',history(observed=True))]:
        for when in ['during','later']:
            rows+=system(z,scope,when,scope=='prior')
    d=pd.DataFrame(rows)
    for _,part in d.groupby(['scope','timing']):
        d.loc[part.index,'holm']=adjust(part.copy()).holm
    ix=d.query("scope=='all'").index
    d.loc[ix,'joint_holm']=adjust(d.loc[ix].copy()).holm
    d.to_csv(root/'system.csv',index=False,float_format='%.8g')
    print(d.query("scope=='all' and outcome.str.endswith('youth')",engine='python').round(3).to_string(index=False))
    print(d.query("scope=='all' and joint_holm<.05").round(3).to_string(index=False))

if __name__=='__main__':run()
