import hashlib
from pathlib import Path
import pandas as pd
import numpy as np
from scipy import stats

raw = Path('source.csv')
assert hashlib.sha256(raw.read_bytes()).hexdigest() == 'f473f38854f400cfefc467c9dfbb8089450856edd2092f46edc4c5ce8d0061f9'
d = pd.read_csv(raw,keep_default_na=False)
d['rule'] = d.school_req.replace({'':'none'})
d['floor'] = d.rule.map({'hsg':1,'somcol':3,'colp':4})
assert len(d) == 4870 and d.ad_id.nunique() == 1323
assert (d.col == d.education.eq(4)).all()
assert (d.educ_req == d.rule.ne('none')).all()
assert d.call.isin([0,1]).all()
assert d.groupby('ad_id')[['city','kind','rule']].nunique().max().max() == 1
job=['manager','supervisor','secretary','off_support','sales_rep','retail_sales']
assert d[job].sum(axis=1).eq(1).all()
d['area']=d[job].idxmax(axis=1)
d.loc[d.groupby('ad_id').area.transform('nunique').gt(1),'area']='inconsistent'
print('Inconsistent vacancy categories',d.loc[d.area.eq('inconsistent'),'ad_id'].nunique())
assert (d.h+d.l == 1).all()
print('Checks:', d[['col','call','educ_req']].mean().to_dict())
print('Requirement share within applications with requirement:',d.query('educ_req==1').rule.value_counts(normalize=True).to_dict())
print('By name group:',d.groupby('race').call.agg(['size','sum','mean']))

d['side'] = np.select([d.education.eq(0), d.rule.eq('none'), d.education.lt(d.floor)],['unknown','unlisted','below'],default='meets')
table=d.groupby(['rule','education','side']).call.agg(['size','sum']).reset_index()
table.to_csv('applications.csv',index=False)
explicit=d.loc[d.educ_req.eq(1)]
summary=[]
for rule in ['all','colp','somcol','hsg']:
    a=explicit if rule=='all' else explicit.loc[explicit.rule.eq(rule)]
    below=a.loc[a.side.eq('below')].groupby('ad_id').call.agg(['size','sum'])
    meets=a.loc[a.side.eq('meets')].groupby('ad_id').call.agg(['size','sum'])
    both=below.join(meets,how='inner',lsuffix='_below',rsuffix='_meets')
    low=both.sum_below.gt(0)
    high=both.sum_meets.gt(0)
    n=len(below)
    k=int(below['sum'].gt(0).sum())
    ci=stats.binomtest(k,n).proportion_ci() if n else (np.nan,np.nan)
    summary.append(dict(rule=rule,ads=a.ad_id.nunique(),below_ads=n,below_apps=below['size'].sum(),below_calls=below['sum'].sum(),
        meets_apps=meets['size'].sum(),meets_calls=meets['sum'].sum(),unknown_apps=a.side.eq('unknown').sum(),
        below_called_ads=k,lower=ci[0],upper=ci[1],both_ads=len(both),both_called=int((low&high).sum()),
        below_only=int((low&~high).sum()),meets_only=int((~low&high).sum()),neither=int((~low&~high).sum())))
pd.DataFrame(summary).to_csv('exceptions.csv',index=False)
x=d.loc[d.education.gt(0)].copy()
x['group']=x.rule.replace({'somcol':'lower','hsg':'lower'})
x['degree']=x.education.eq(4)
x['meets']=x.education.ge(x.floor)
features=['years_exp','honors','computer_skills','special_skills','volunteer','n_jobs','work_in_school','emp_holes']
rng=np.random.default_rng(260123)
def paired(a,side,extra):
    keys=['ad_id','group','city','kind','area']
    fields=['call']+features
    g=a.groupby(keys+extra+[side])[fields].mean()
    q=g.unstack(side).dropna()
    gaps=q.xs(True,axis=1,level=1) - q.xs(False,axis=1,level=1)
    gaps['below_rate']=q[('call',False)]
    gaps['above_rate']=q[('call',True)]
    gaps['callback']=(gaps.below_rate+gaps.above_rate).gt(0)
    return gaps.groupby(level=keys).mean().reset_index()
def interval(v):
    if len(v)<10:return [np.nan,np.nan]
    means=rng.choice(v,size=(10000,len(v))).mean(axis=1)
    return np.quantile(means,[.025,.975])
def summarize(z,label):
    output=[]
    for key,g in z.groupby("group"):
        lo,hi=interval(g.call.to_numpy())
        output.append(dict(sample=label,group=key,ads=len(g),callback_ads=g.callback.gt(0).sum(),
                 below_rate=g.below_rate.mean(),above_rate=g.above_rate.mean(),gap=g.call.mean(),
                 lo=lo,hi=hi))
    return output
tests=[]
rows=[]
balance=[]
matched=[]
for label,data,extra in [('main',x,[]),('some_college',x.loc[x.education.ge(3)],[]),
                        ('same_quality',x,['h']),('quality_and_name',x,['h','race'])]:
    z=paired(data,'degree',extra)
    rows+=summarize(z,label)
    for key,g in z.groupby('group'):
        balance.append(dict(sample=label,group=key,ads=len(g),**g[features].mean().to_dict()))
    one=z.loc[z.group.eq('colp')]
    for other in ['none','lower']:
        two=z.loc[z.group.eq(other)]
        p=lo=hi=np.nan
        if min(len(one),len(two))>=10:
            bon=stats.ttest_ind(one.call,two.call,equal_var=False)
            p=bon.pvalue
            c=bon.confidence_interval()
            lo,hi=c.low,c.high
        tests.append(dict(sample=label,comparison=other,degree_ads=len(one),control_ads=len(two),
                          gap=one.call.mean()-two.call.mean(),lo=lo,hi=hi,p=p))
        for category in ['kind','area']:
            cells=['city',category]
            ref=one.query('area!="inconsistent" or @category=="kind"').groupby(cells).agg(n=('call','size'),g=('call','mean'),cb=('callback',lambda x:(x>0).sum()))
            ctrl=two.query('area!="inconsistent" or @category=="kind"').groupby(cells).agg(n=('call','size'),g=('call','mean'),cb=('callback',lambda x:(x>0).sum()))
            pair=ref.join(ctrl,how='inner',lsuffix='_degree',rsuffix='_control')
            if len(pair):
                w=pair.n_degree
                matched.append(dict(sample=label,comparison=other,coverage=category,cells=len(pair),degree_ads=w.sum(),control_ads=pair.n_control.sum(),
                                    degree_calls=pair.cb_degree.sum(),control_calls=pair.cb_control.sum(),degree_gap=np.average(pair.g_degree,weights=w),
                                    control_gap=np.average(pair.g_control,weights=w),gap=np.average(pair.g_degree-pair.g_control,weights=w)))
z=paired(x.loc[x.educ_req.eq(1)].assign(group='pooled'),'meets',[])
rows+=summarize(z,'all_rules')
z=paired(x.loc[x.educ_req.eq(1)].assign(group=lambda r:r.rule),'meets',[])
rows+=summarize(z,'own_rule')
out=pd.DataFrame(tests)
p=out.p.dropna().sort_values()
out.loc[p.index,'holm']=(p*np.arange(len(p),0,-1)).cummax().clip(upper=1)
out.to_csv('contrasts.csv',index=False)
pd.DataFrame(rows).to_csv('within.csv',index=False)
pd.DataFrame(matched).to_csv('occupation.csv',index=False)
pd.DataFrame(balance).to_csv('balance.csv',index=False)
