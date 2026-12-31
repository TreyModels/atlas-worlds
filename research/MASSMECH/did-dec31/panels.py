from pathlib import Path
import pandas as pd,numpy as np
from zipfile import ZipFile
R=Path.home()/'code/atlas-wt-massmech-dec30/research/MASSMECH'
C=R/'council-dec30'
def read(path):return pd.read_csv(R/path,low_memory=False)
s=read('trajectories/data/panel.csv.gz')
d=read('trajectories/data/school_structure.csv.gz')
s=s.merge(d.rename(columns={'duration':'years'}),on=['code','year','stage'],how='left',validate='one_to_one')
s['enrolment']=s.roll/s.age*100
s['teacher_density']=100*s.staff/s.age
s['pupil_teacher']=s.roll/s.staff
for x in ['roll','age','staff','income','real_total','population']:
    s['log_'+x]=100*np.log(s[x].where(s[x]>0))
s['percapita']=s.log_real_total-s.log_population
s['log_rate']=s.log_roll-s.log_age
s['log_density']=s.log_staff-s.log_age
s['log_pupil_teacher']=s.log_roll-s.log_staff
s['expenditure']=s.real_total/s.population
s['flagged']=s[['age_flag','roll_flag']].notna().any(axis=1)
s['staff_bad']=s.staff_flag.notna()
s['grade_end']=s.entry+s.years
s['growth']=s.groupby(['code','stage']).log_roll.diff()
s['region']=s.region.fillna('unknown')
s=s.sort_values(['code','stage','year'])
s['constant']=s.groupby(['code','stage']).grade_end.transform(lambda x:x.rolling(7).std().eq(0))
s['constant']&=s.groupby(['code','stage']).entry.transform(lambda x:x.rolling(7).std().eq(0))
s.loc[s.stage=='tertiary','constant']=True
s['constant']=s.groupby(['code','stage']).constant.shift(-2)
s['prior_age']=s.groupby(['code','stage']).log_age.shift(1)
s.to_csv('school.csv',index=False)
g=read('council-dec30/guarantees/windows.csv').query("level=='1T3' and common=='ok'")
q=read('council-dec30/guarantees/reports.csv').query("edition=='nov' and id.str.endswith('1T3')",engine='python')
q['id']=q.id.str.split('.').str[2]
q=q.pivot(index=['code','year'],columns='id',values='value').reset_index()
x=g[['code','t']].rename(columns={'t':'year'}).merge(q,validate='one_to_one').sort_values(['code','year'])
for field in ['COMP','FREE']:
    x[field+'_old']=x.groupby('code')[field].shift(1)
    x[field+'_delta']=x[field]-x[field+'_old']
    x[field+'_future']=x.groupby('code')[field].shift(-2)
    x[field+'_past']=x.groupby('code')[field].shift(4)
    x[field+'_stable']=x[field+'_future'].eq(x[field])&x[field+'_past'].eq(x[field+'_old'])&x.groupby('code')[field].transform(lambda y:y.rolling(4).std().shift(1).eq(0))&x.groupby('code')[field].shift(-1).eq(x[field])
x=x[x.groupby('code').year.shift(-2).eq(x.year+2)&x.groupby('code').year.shift(4).eq(x.year-4)]
x=x[x.COMP_stable&x.FREE_stable&(x.COMP_old>0)&(x.FREE_old>0)]
x['policy']=np.select([(x.COMP_delta>0)&(x.FREE_delta>0),(x.COMP_delta>0)&(x.FREE_delta==0),(x.FREE_delta>0)&(x.COMP_delta==0),(x.COMP_delta==0)&(x.FREE_delta==0)],['joint','comp_only','free_only','stable'],'other')
x=x[x.policy!='other'].copy()
x.to_csv('policy.csv',index=False)
print(x.groupby('policy').code.agg(['size','nunique']))
cr=[]
with ZipFile(Path.home()/'overnight-research-local/comparative-transitions-dec26/sdg202611.zip') as z:
 for part in pd.read_csv(z.open('SDG_DATA_NATIONAL.csv'),chunksize=200000,low_memory=False):
    cr.append(part[part.INDICATOR_ID.isin(['CR.1','CR.2','CR.3','CR.MOD.1','CR.MOD.2','CR.MOD.3'])&part.MAGNITUDE.isna()&part.QUALIFIER.isna()])
c=pd.concat(cr).rename(columns={'COUNTRY_ID':'code','YEAR':'year','VALUE':'completion'})
c=c[c.completion.between(0,100)]
c['stage']=c.INDICATOR_ID.str[-1].map({'1':'primary','2':'lower','3':'upper'})
c['kind']=np.where(c.INDICATOR_ID.str.contains('MOD'),'modelled','reported')
c=c.pivot(index=['code','year','stage'],columns='kind',values='completion').reset_index()
c.to_csv('completion.csv',index=False)
