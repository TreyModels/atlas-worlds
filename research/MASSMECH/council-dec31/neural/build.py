"""Assemble country-year observations, retaining source-specific series."""
from pathlib import Path
import pandas as pd
import numpy as np
import hashlib
import os
root=Path(__file__).resolve().parent
repo=Path(os.environ.get('MASSMECH_ROOT',root.parent.parent))
keys=['code','year']
inputs=[]
def read(name):
    p=repo/name
    inputs.append((name,hashlib.sha256(p.read_bytes()).hexdigest()))
    return pd.read_csv(p,low_memory=False).rename(columns={'country':'code','iso':'code'})
def keyed(x):
    assert not x.duplicated(keys).any()
    return x.set_index(keys)
def join(x,name,fields,tag):
    return x.join(keyed(name[keys+fields]).add_prefix(tag))
def build():
    x=keyed(read('did-economy/econ.csv.gz')).drop(columns=['income_base','source_model'])
    x=x[x.index.get_level_values('code')!='USA'].sort_index()
    region=x.pop('region')
    income=read('matrix-dec31/income.csv').set_index('iso_code').income_group
    x['income_group']=x.index.get_level_values('code').map(income)
    x['region']=region
    g=keyed(read('council-dec31/alignment/grade-series.csv.gz'))
    for k in g.columns:x[k]=g[k]
    y=read('council-dec31/youth-global/panel.csv.gz')
    x=join(x,y,['youth_u','all_u','youth_lfp','youth_emp','neet','women_u','men_u','youth','adult_count','adult_u','youth_excess','youth_unemp_pop','upper_net','lower_net','primary_net'],'y_')
    y=read('council-dec31/youth-global/age_series.csv.gz').drop_duplicates(keys,keep=False)
    x=join(x,y,['u_15_19','u_20_24','u_25_29','u_adult','emp_15_19','emp_20_24','emp_25_29','lf_20_24','lf_25_29'],'survey_')
    r=read('did-economy/observed.csv.gz').drop_duplicates(keys,keep=False)
    for k in ['observed_employees_share','observed_farm_share','formal_share','informal_rate']:
        r[k]=r[k].where(r[k].between(0,100))
    x=join(x,r,['observed_jobs_log','observed_employees_log','observed_employees_share','observed_farm_share','formal_share','informal_rate','real_monthly_pay','real_hourly_pay'],'observed_')
    z=read('did-administration/country_year.csv.gz')
    x=join(x,z,['clerical','clerical_share','admin_rate','clerical_rate'],'public_')
    x=join(x,read('council-dec31/youth-graduates/degree.csv'),['degree_rate'],'first_')
    b=read('eight-studies/04/data/births.csv')
    b['births']=100*np.log(b.Births.where(b.Births>0))
    for shift in [0,6,12,18]:
        f=b[['code','year','births']].copy()
        f.year+=shift
        x=join(x,f,['births'],f'lag{shift}_')
    z=read('council-dec31/birth-flows/annual.csv')
    z=z[z.jan_last_birth<=z.year].drop_duplicates(keys+['stage'])
    for stage,v in z.groupby('stage'):
        x=join(x,v,['jan'],stage+'_birth_')
    s=read('council-dec31/age-staff/annual.csv.gz')
    s=s[s.edition.eq('nov')]
    for f in ['qualified_count','professional','academic','private_count','public_count','entry','duration']:
        if f.endswith('count'):s[f]=100*np.log(s[f].where(s[f]>0))
    for stage,v in s.groupby('stage'):
        x=join(x,v,['qualified_count','professional','academic','private_count','public_count','entry','duration'],stage+'_staff_')
    f=read('council-dec31/finance/annual.csv')
    costs=[k for k in f if k.startswith('b_')]
    for k in costs:
        f[k]=100*f[k]/f.b_total_expend.where(f.b_total_expend>0)
        f[k]=f[k].where(f[k].between(0,100))
    x=join(x,f,[k for k in costs if k!='b_total_expend'],'finance_')
    c=read('council-dec31/youth-entry/occupation_counts.csv.gz').drop_duplicates(keys,keep=False)
    for level in ['ADV','INT','TOTAL']:
        c['skill_'+level]=100*c['L34_'+level]/c['TOTAL_'+level].where(c['TOTAL_'+level]>0)
        c['skill_'+level]=c['skill_'+level].where(c['skill_'+level].between(0,100))
    c['graduate_share']=100*c.TOTAL_ADV/c.TOTAL_TOTAL
    c['intermediate_share']=100*c.TOTAL_INT/c.TOTAL_TOTAL
    x=join(x,c,['skill_ADV','skill_INT','skill_TOTAL','graduate_share','intermediate_share'],'jobs_')
    c=read('council-dec31/youth-entry/age_occupation.csv.gz').drop_duplicates(keys,keep=False)
    for age in ['20','25']:c['high_'+age]=100*c['L34_'+age]/c['TOTAL_'+age].where(c['TOTAL_'+age]>0)
    x=join(x,c,['high_20','high_25'],'age_')
    a=read('council-dec31/youth-graduates/attainment.csv.gz')
    for age,v in a.groupby('age'):
        m=v.pivot(index=keys+['source'],columns='edu',values='POP_3WAP').reset_index().drop_duplicates(keys,keep=False)
        m['grad']=100*m.ADV/m.TOTAL
        m['intermediate']=100*m.INT/m.TOTAL
        x=join(x,m,['grad','intermediate'],'age'+age[:2]+'_')
    a=read('council-dec31/youth-level/observed.csv.gz')
    a=a[a.clean&a.type.isin(['ey','uy','py'])&a.age.isin(['20-24','25-29'])&a.education.isin(['advanced','intermediate'])]
    a['measure']=a.age.str[:2]+'_'+a.education+'_'+a.type
    q=a.pivot(index=keys+['source'],columns='measure',values='value').reset_index().drop_duplicates(keys,keep=False)
    x=join(x,q,[k for k in q if k not in keys+['source']],'age_')
    a=read('council-dec31/youth-students/rates.csv.gz')
    for age,v in a[a.age.isin(['20-24','25-29'])].groupby('age'):
        x=join(x,v.drop_duplicates(keys,keep=False),['student_share','u_NO','u_YES','employed_NO','employed_YES'],'study'+age[:2]+'_')
    # Restrict the non-logged school, population and employment counts to nonnegative values.
    numeric=x.select_dtypes(include='number').replace([np.inf,-np.inf],np.nan)
    x[numeric.columns]=numeric
    x=x.reset_index()
    x.to_csv(root/'panel.csv.gz',index=False,compression={'method':'gzip','mtime':0},float_format='%.10g')
    pd.DataFrame(inputs,columns=['source','sha256']).to_csv(root/'inputs.csv',index=False)
    print(x.shape,x.code.nunique(),x.year.min(),x.year.max())
    print(x[['upper_skilled','jobs_skill_INT','age_25_intermediate_ey','age_high_25','y_youth_u','primary_completion','upper_completion','tertiary_gross','upper_pupils','upper_teachers','upper_real_pay']].count())
if __name__=='__main__':build()
