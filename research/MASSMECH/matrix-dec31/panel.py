from pathlib import Path
import numpy as np
import pandas as pd

R=Path(__file__).resolve().parent.parent
if not (R/'trajectories').exists():
    R=Path.home()/'code/atlas-wt-massmech-dec30/research/MASSMECH'
def read(path):
    return pd.read_csv(R/path,low_memory=False)
def log(x):
    return 100*np.log(x.where(x>0))
def stable(d):
    d=d.rename(columns={'iso':'code'})
    sizes=d.groupby(['code','source']).year.nunique().sort_values(ascending=False)
    keep=sizes.reset_index().drop_duplicates('code')[['code','source']]
    return d.merge(keep).set_index(['code','year'])
s=read('trajectories/data/panel.csv.gz').merge(read('trajectories/data/school_structure.csv.gz').rename(columns={'duration':'years'}),on=['code','year','stage'],how='left')
s=s.merge(pd.read_csv('completion.csv'),on=['code','year','stage'],how='left').set_index(['code','year']).sort_index()
v=s[s.stage=='primary'].copy()
p=pd.DataFrame(index=v.index)
units={}
def put(n,x,u='pp'):
    assert x.index.is_unique,n
    p[n]=x
    units[n]=u
for k in ['urban','wage_emp','electricity','dpt','duration']:
    put(k,v[k],'years' if k=='duration' else 'pp')
put('fertility',v.fertility,'births')
put('gdp_pc',log(v.income),'log')
put('population',log(v.population),'log')
m=read('stage-mechanisms/data/aggregate.csv.gz').query("stage=='primary'").set_index(['code','year'])
for k in ['farm','admin','tax_share','adult_lower','adult_upper','adult_tertiary']:
    put(k,m[k])
put('productivity',log(m.productivity),'log')
put('household_gdp',v.H,'% GDP')
put('consumption_pc',log(read('council-dec30/consumption/data/consumption.csv.gz').set_index(['code','year']).cons_pc),'log')
for stage,d in s.groupby('stage'):
    a=d.roll.where(d[["age_flag","roll_flag"]].isna().all(axis=1))
    b=d.staff.where(d.staff_flag.isna())
    age=d.age
    for k,x,u in [('pupils',log(a),'log'),('age',log(age),'log'),('gross',100*a/age,'pp'),('teachers',log(b),'log'),('teachers_per_child',log(b/age),'log'),('pupils_per_teacher',log(a/b),'log'),('private',d.private_share,'pp')]:
        put(stage+'_'+k,x,u)
    if stage!='tertiary':
        put(stage+'_completion',d.modelled)
        put(stage+'_survey',d.reported)
    if stage!='lower':
        put(stage+'_budget',log(d.real_total.where(d.spend_flag.isna())),'log')
        put(stage+'_budget_pc',log(d.real_total.where(d.spend_flag.isna())/d.population),'log')
        put(stage+'_premium',stable(d.reset_index()).W,'log')
for k in ['upper','tertiary']:
    put(k+'_entry_pool',p[k+'_age']+log(p['lower_completion' if k=='upper' else 'upper_completion']/100),'log')
p.rename(columns=lambda k:k.replace('upper_budget','secondary_budget').replace('upper_premium','secondary_premium'),inplace=True)
units={k.replace('upper_budget','secondary_budget').replace('upper_premium','secondary_premium'):u for k,u in units.items()}
d=read('council-dec30/growth/results/annual_checks.csv').set_index(['code','year'])
f=d.b_educ_foreign
b=d.b_educ
ok=(~d.flag&~d.stp)&(b>0)&f.between(0,b)&d.b_total_expend.ge(b)&d.deflator_wdi.gt(0)
put('foreign_share',(100*f/b).where(ok))
put('education_share',(100*b/d.b_total_expend).where(ok))
put('public_budget',log((b/d.deflator_wdi).where(ok)),'log')
put('domestic_budget',log(((b-f)/d.deflator_wdi).where(ok)),'log')
put('foreign_real',log((f/d.deflator_wdi).where(ok)),'log')
aid=read('council-dec30/external_spending/national.csv').pivot(index=['code','year'],columns='modality',values='usd_2024')
for k,x in [('aid',aid._T),('aid_net',aid._T-aid.E01-aid.E02)]:
    put(k,x.where(x>=0)/1e6,'USD m')
r=read('council-dec30/repeaters/primary.csv.gz').set_index(['code','year'])
put('primary_repeat',100*r.R/r['T'])
put('primary_repeater_count',log(r.R),'log')
put('primary_nonrepeat',log(r['T']-r.R),'log')
d=pd.read_csv('uis.csv').pivot(index=['COUNTRY_ID','YEAR'],columns='INDICATOR_ID',values='VALUE')
d.index.names=['code','year']
put('primary_non_survival',100-d['SR.1.GLAST.CP'])
for level,stage,one,two in [(1,'primary','21500','21502'),(2,'lower_general','41933','41934')]:
    rate1=d[f'REPR.{level}.G1.CP']
    rate2=d[f'REPR.{level}.G2.CP']
    n1=100*d[one]/rate1.where(rate1>=.1)
    n2=100*d[two]/rate2.where(rate2>=.1)
    promoted=(n2-d[two]).reset_index()
    promoted.year-=1
    promoted=promoted.set_index(['code','year']).iloc[:,0]
    loss=100-rate1-100*promoted/n1
    put(stage+'_grade1_loss',loss.where(loss.between(0,100)&(n1>=100)))
    put(stage+'_grade1_repeat',rate1)
    put(stage+'_grade1_size',log(n1),'log')
for stage,q in read('council-dec30/qualified_support/periods.csv').groupby('level'):
    put(stage+'_qualified',q.set_index(['code','start']).S0)
lab=stable(read('progression-dec30/labour/labour_panel.csv'))
prime=stable(read('progression-dec30/labour/age_panel.csv').query("age=='Y25-54'"))
occ=read('progression-dec30/labour/occupation_panel.csv')
for j,stage in enumerate(['primary','lower','upper'],1):
    put(stage+'_paid',lab['paid_'+str(j)])
    put(stage+'_employment',lab['emp_'+str(j)])
    put(stage+'_expected_pay',100*lab['real_'+str(j)]+log(lab['paid_'+str(j)]/100),'log')
    put(stage+'_adult_share',lab['spread'+str(j)])
    put(stage+'_prime_self_other',prime['emprate'+str(j)]-prime['paidrate'+str(j)])
    put(stage+'_real_pay',lab['real_'+str(j)]*100,'log')
    put(stage+'_hourly',lab['realhour_'+str(j)]*100,'log')
    for k in ['paid','emp','informal']:
        put(stage+'_prime_'+k,prime[k+'rate'+str(j)])
    o=stable(occ[occ.level==j])
    put(stage+'_skilled',o.L34)
    put(stage+'_low_skill',o.L1)
    put(stage+'_prime_skilled_lo',o.L34_lo)
    put(stage+'_prime_skilled_hi',o.L34_hi)
p=p.copy()
p['region']=v.region
p['income_base']=v.income
p['country']=p.index.get_level_values(0)
p['year']=p.index.get_level_values(1)
p.to_csv('panel.csv.gz',index=False)
pd.Series(units,name='unit').rename_axis('variable').to_csv('units.csv')
print(p.shape,p[['aid','aid_net','foreign_share']].eq(0).sum())
print(p[['primary_grade1_loss','lower_general_grade1_loss','primary_prime_skilled_lo','primary_real_pay']].count())
