import pandas as pd
import numpy as np
from scipy.stats import t
w=pd.read_csv('timing_windows.csv')
def score(g,mode):
    q=np.sqrt(1/g.groupby('iso').iso.transform('size').to_numpy())[:,None]
    x=g[['cost_early','school_late','school_early','cost_late']].to_numpy()
    controls=[np.ones(len(g))]
    if mode!='raw':controls.extend([g['first']-2010,g.u,g.v])
    if mode=='levels':controls.extend([g.school_start,g.cost_start])
    X=np.column_stack(controls)*q
    y=x*q
    r=y-X@np.linalg.lstsq(X,y,rcond=None)[0]
    c=(r.T@r)/np.sqrt(np.outer((r*r).sum(0),(r*r).sum(0)))
    return np.array([c[0,1],c[2,3],c[0,1]-c[2,3],c[0,2],c[1,3]])
out=[]
for group,g in w.groupby(['calendar','measure','stage','cost']):
    calendar,measure,stage,cost=group
    subsets=[('all',g),('stable',g[g.old_change<=10]),('no2020',g[~g[['first','middle','last']].eq(2020).any(axis=1)]),('middle_income',g[~g.income.str.startswith('Low ')]),('first',g.sort_values('first').groupby('iso').head(1))]
    if measure=='enrolment':subsets.append(('clean',g[g.clean==1]))
    for sample,s in subsets:
        m=s.iso.nunique()
        if m<8:continue
        for mode in ['raw','calendar','levels']:
            v=score(s,mode)
            loo=np.array([score(s[s.iso!=iso],mode) for iso in s.iso.unique()])
            se=np.sqrt((m-1)*loo.var(0))
            half=t.ppf(.975,m-1)*se
            for j,dir in enumerate(['cost_first','school_first','difference','early_same','late_same']):
                out.append(dict(calendar=calendar,measure=measure,stage=stage,cost=cost,sample=sample,mode=mode,direction=dir,n=len(s),countries=m,low=s[s.income.str.startswith('Low ')].iso.nunique(),r=v[j],lo=v[j]-half[j],hi=v[j]+half[j],p=2*t.sf(abs(v[j]/se[j]),m-1),loo_min=loo[:,j].min(),loo_max=loo[:,j].max()))
f=pd.DataFrame(out)
for _,g in f.query("sample=='all' and mode=='calendar' and direction in ['cost_first','school_first']").groupby(['calendar','measure']):
    p=g.p.sort_values()
    f.loc[p.index,'holm']=(p*np.arange(len(p),0,-1)).cummax().clip(upper=1)
f.to_csv('timing_results.csv',index=False)
print(f.query("calendar=='spaced' and sample=='all' and mode=='calendar' and direction in ['cost_first','school_first','difference']")[['measure','stage','cost','direction','n','countries','low','r','lo','hi','holm']].round(2).to_string(index=False))
print(f.query("calendar=='fixed3' and sample=='all' and mode=='calendar' and direction in ['cost_first','school_first']").pivot(index=['measure','stage','cost'],columns='direction',values='r').round(2))
