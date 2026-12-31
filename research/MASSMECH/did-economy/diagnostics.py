from econ import *
from pair import compare
from scipy.stats import false_discovery_control
s=pd.read_csv('pairs.csv.gz')
r=pd.read_csv('results.csv.gz')
h=pd.read_csv('historical.csv')
l=pd.read_csv('jobs_to_school.csv.gz')
c=pd.read_csv('common.csv.gz')
d=pd.concat([a.assign(source_table=b) for a,b in [(s,'pairs'),(r,'four_group'),(h,'historical'),(l,'jobs_to_school'),(c,'common')]],ignore_index=True)
v=d.change_p.fillna(1).values
ix=np.argsort(v)
d['joint_holm']=np.minimum(1,np.maximum.accumulate(v[ix]*np.arange(len(v),0,-1)))[np.argsort(ix)]
d['joint_by']=false_discovery_control(v,method='by')
d['joint_bh']=false_discovery_control(v,method='bh')
d.to_csv('joint.csv.gz',index=False)
print('joint',len(d),d.change_p.count(),(d.joint_holm<.05).sum(),(d.joint_by<.05).sum(),(d.joint_bh<.05).sum())
print(d.query("joint_holm<.05")[['school','outcome','contrast','change','joint_holm']].round(4).to_string(index=False))
influence=[]
for _,q in s.query("change_holm<.05").iterrows():
    z,at=windows(3)
    z['arm']=group(at,'gdp_pc',q.school,'base')
    z['initial']=at(q.outcome,0)
    z['income']=at('gdp_pc',0)
    z['school0']=at(q.school,0)
    z['economic_trend']=at('gdp_pc',0)-at('gdp_pc',-1)
    z['school_trend']=at(q.school,0)-at(q.school,-1)
    z['early']=at(q.outcome,-1)-at(q.outcome,-2)
    z['prior']=at(q.outcome,0)-at(q.outcome,-1)
    z['trend']=z.prior
    z['during']=at(q.outcome,1)-at(q.outcome,0)
    z['after']=at(q.outcome,2)-at(q.outcome,1)
    z=z[support(at,q.school)].dropna(subset=['arm','prior','during','after'])
    ca,cb=(3,0) if q.contrast=='both_vs_neither' else (2,0)
    z=z[z.arm.isin([ca,cb])]
    tag=dict(school=q.school,outcome=q.outcome,original=q.change)
    for k,subset in [('original',z),('exclude ZWE',z[z.code!='ZWE']),('both prior windows',z.dropna(subset=['early'])),('both prior windows without ZWE',z.dropna(subset=['early']).query("code!='ZWE'")),('2006 onwards',z[z.year>=2006]),('2010 onwards',z[z.year>=2010]),('LMIC',z[z.lmic])]:
        a=compare(subset,tag,q.method,ca,cb,q.contrast)
        if a:influence.append(dict(a,check=k))
    for k in z.code.unique():
        a=compare(z[z.code!=k],tag,q.method,ca,cb,q.contrast)
        if a:influence.append(dict(a,check='omit '+k))
df=pd.DataFrame(influence)
df.to_csv('influence.csv',index=False)
print(df.query("check=='exclude ZWE'")[['school','outcome','method','contrast','original','change','change_lo','change_hi']].round(2).to_string(index=False))
print('original check',np.allclose(df.query("check=='original'").original,df.query("check=='original'").change))
# Standardized reweighting: calendar support plus same pre-event bands in schooling and per capita income.
# Balance prior employment growth using a coarse sign split, never the exposure window itself.
b=[]
for st in ['primary_completion','lower_completion','upper_completion','tertiary_gross','primary_gross','lower_gross','upper_gross']:
    a,at=windows(3)
    a['arm']=group(at,'gdp_pc',st,'base')
    a['pre_school']=at(st,0)
    a['pre_gdp']=at('gdp_pc',0)
    a['pre_school_change']=at(st,0)-at(st,-1)
    a['pre_gdp_change']=at('gdp_pc',0)-at('gdp_pc',-1)
    a['band']=np.floor(a.pre_school/20)
    a['income_band']=np.floor(a.pre_gdp/100)
    a['growing_before']=a.pre_gdp_change>0
    a['earlier_school']=a.pre_school_change>0
    for x in ['employment_growth','wage_growth','nonfarm_growth','farm_growth','farm_share','wage_share','urban_share','employment_rate','net_job_rate']:
        z=a.copy()
        z['prior']=at(x,0)-at(x,-1)
        z['during']=at(x,1)-at(x,0)
        z['after']=at(x,2)-at(x,1)
        z['early']=at(x,-1)-at(x,-2)
        z=z[support(at,st)].dropna(subset=['arm','prior','during','after','early','pre_school_change','pre_gdp_change'])
        for label,keys in [('prior school & income',['year','band','income_band']),('prior direction',['year','growing_before','earlier_school']),('prior schooling',['year','band']),('prior earnings',['year','income_band'])]:
            u=z.copy()
            u['original_year']=u.year
            u['year']=u.groupby(keys).ngroup()
            for ca,cb,contrast in [(3,2,'school_when_growing'),(1,0,'school_when_flat'),(3,0,'both_vs_neither')]:
                q=compare(u,dict(school=st,outcome=x,rule=label,unit=unit(x)),'year',ca,cb,contrast)
                if q:b.append(q)
bb=corrected(pd.DataFrame(b))
bb.to_csv('prebalanced.csv',index=False)
print('prebalanced',len(bb),sum(bb.change_holm<.05))
print(bb.query("school=='upper_completion' and outcome=='employment_growth' and contrast=='school_when_growing'")[['rule','treated','controls','change','change_lo','change_hi','placebo']].round(2).to_string(index=False))
