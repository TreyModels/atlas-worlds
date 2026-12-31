"""Vintages and reporting checks on the unchanged modelled youth outcomes."""
import pandas as pd
import numpy as np
from pathlib import Path
from models import *
v=pd.read_csv(here.parent/'age-staff'/'annual.csv.gz',low_memory=False)
v=v[v.stage.eq('upper')].set_index(['code','year','edition']).sort_index()
f=v.xs('feb',level='edition')
u=v.xs('nov',level='edition')
features=['roll','age','gross','clean','entry','duration','valid','staff','staff_clean','net','age_count','outside']
def outcome_copy(x,v,suffix,lag):
    p=v[features].copy().reset_index()
    p.year+=lag
    return x.merge(p.add_suffix(suffix).rename(columns={'code'+suffix:'code','year'+suffix:'year'}),on=['code','year'],validate='1:1')
for y,df in [('feb',f),('nov',u)]:
    for offset,n in [(3,'base'),(0,'end'),(-3,'future')]:
        x=outcome_copy(x,df,y+n,offset)
assert np.max(np.abs(x.upper_gross-x.grossnovend))<1e-7
base=x.copy()
base['feb_change']=(base.grossfebend-base.grossfebbase)/5
base['feb_cohort']=100*np.log(base.agefebend/base.agefebbase)
base['feb_declining']=base.rollfebend<base.rollfebbase
base['same_roll']=base.rollnovend.eq(base.rollfebend)&base.rollnovbase.eq(base.rollfebbase)
base['same_cohort']=base.agenovend.eq(base.agefebend)&base.agenovbase.eq(base.agefebbase)
base['stable_duration']=base.durationnovend.eq(base.durationnovbase)&base.entrynovend.eq(base.entrynovbase)
base['consistent']=base.cleannovbase&base.cleannovend
base['stay_clean']=base.consistent&base.cleannovfuture
base['stable_agreement']=base.same_roll&base.same_cohort&base.stable_duration
base['staff_change']=np.log(base.staffnovend/base.staffnovbase)*100
base['net_change']=(base.netnovend-base.netnovbase)/5
base['age_count_change']=np.log(base.age_countnovend/base.age_countnovbase)*100
base['age_revised']=np.abs(base.feb_cohort-base.age_delta)
base['net_avail']=base.consistent&base.validnovbase&base.validnovend
base['contraction']=base.roll_delta.lt(0)
base['shrinking_age']=base.age_delta.lt(0)
base['growth_raw']=base.growth.copy()
base['sign_changed']=base.feb_declining.ne(base.contraction)
print('Support',base[['same_roll','same_cohort','stable_duration','consistent','stay_clean','stable_agreement','net_avail']].sum().to_dict())
paired=base.dropna(subset=['feb_change','feb_cohort','grossfebfuture'])
print('Revised counts',paired.groupby(['contraction','feb_declining']).size().to_dict())
print('Age cohort revision p50 p90 p99',paired.age_revised.quantile([.5,.9,.99]).to_dict())
for tag,m in [('all',base),('common',paired),('same_pupils',base[base.same_roll]),('same_cohort',base[base.same_cohort]),
              ('stable_duration',base[base.stable_duration]),('clean',base[base.consistent]),
              ('clean_all_three',base[base.stay_clean]),('all_checks',base[base.stable_agreement&base.stay_clean]),
              ('clean_net',base[base.net_avail])]:
    for group,d in [('all',m),('contracting',m[m.contraction]),('growing',m[~m.contraction])]:
        if d.code.nunique()<15 or len(d)<80:continue
        fit(tag+'_'+group,d)
for group,d in [('all',paired),('contracting',paired[paired.feb_declining]),('growing',paired[~paired.feb_declining])]:
    fit('feb_'+group,d,['feb_change'],['grossfebbase','youth_u3','gdp_log3','fiscal','feb_cohort'])
s=base[base.staff_cleannovend&base.staff_cleannovbase].dropna(subset=['staff_change'])
for group,d in [('stable_staff',s),('staff_grows',s[s.staff_change>0]),('staff_falls',s[s.staff_change<0])]:
    if len(d)>100:fit(group,d)
for group,d in [('contracting',base[base.contraction]),('growing',base[~base.contraction])]:
    pop=d[d.net_avail].copy()
    if len(pop)<80:continue
    fit('net_'+group,pop,['net_change'],['netnovbase','youth_u3','gdp_log3','fiscal','age_delta'])
    fit('age_count_'+group,pop,['age_count_change'],['netnovbase','youth_u3','gdp_log3','fiscal','age_delta'])
pd.DataFrame(out).to_csv(here/'reporting.csv',index=False,float_format='%.8g')
