"""Pretrend and influence diagnostics for the observed matching comparisons."""
import numpy as np
import pandas as pd
from scipy.stats import t
from reach import out,schools,holm

pairs=pd.read_csv(out/'pairs.csv.gz').query("spec=='primary_match'")
outcomes=[];influence=[]
def summary(q,response):
    n=len(q);g=len(set(q.high)|set(q.low))
    ans=dict(pairs=n,systems=g)
    if min(g,n)<10:return ans
    x=q['delta_'+q.service.iloc[0]].to_numpy()
    y=q[response].to_numpy();b=y.sum()/sum(x)
    u=(y-b*x)/sum(x)
    cluster=pd.Series(np.r_[u,u],index=list(q.high)+list(q.low)).groupby(level=0).sum()
    dyad=pd.Series(u,index=['-'.join(sorted(p)) for p in zip(q.high,q.low)]).groupby(level=0).sum()
    var=(cluster@cluster-dyad@dyad)*g/(g-1)
    if var<=0:return ans
    se=np.sqrt(var)
    w=t.ppf(.975,g-1)*se
    return ans|dict(estimate=10*b,lo=10*(b-w),hi=10*(b+w),p=2*t.sf(abs(b/se),g-1))
for (stage,service),q in pairs.groupby(['stage','service']):
    q=q.copy()
    s=schools[stage]
    def prior(row):
        h,l,yr=row.high,row.low,int(row.year)
        if yr-5 not in s.columns:return np.nan
        return (s.at[h,yr]-s.at[h,yr-5])-(s.at[l,yr]-s.at[l,yr-5])
    q['pre']=q.apply(prior,axis=1);q['post']=q['change_'+stage];q['acceleration']=q.post-q.pre
    for code in sorted(set(q.high)|set(q.low)):
        subset=q[(q.high!=code)&(q.low!=code)]
        x=subset['delta_'+service]
        influence.append(dict(stage=stage,service=service,omitted=code,pairs=len(subset),
                              estimate=10*subset.post.sum()/x.sum()))
    qq=q.dropna(subset=['pre'])
    for label in ['pre','post','acceleration']:
        outcomes.append(dict(stage=stage,service=service,outcome=label,**summary(qq,label)))
d=pd.DataFrame(outcomes)
d['holm24']=holm(d.p,24);d.to_csv(out/'momentum.csv',index=False)
pd.DataFrame(influence).to_csv(out/'country_omissions.csv',index=False)
