import numpy as np
import pandas as pd
from scipy.stats import t
w=pd.read_csv('feedback_windows.csv')
w=w[(w.stage=='upper')&(w.access=='rate')&w.income.str.startswith(('Low ','Lower ','Upper '),na=False)]
def effect(g,y,extra=()):
    q=1/np.sqrt(g.groupby('iso').iso.transform('size').to_numpy())
    X=np.column_stack([np.ones(len(g)),g[['gain','pupils_early','completion0','rate0','first','u','v',*extra]]])*q[:,None]
    B=np.linalg.pinv(X)
    b=B@(q*y)
    scores=pd.Series(B[1]*(q*y-X@b)).groupby(g.iso.to_numpy()).sum()
    m=len(scores)
    se=np.sqrt((scores**2).sum()*m/(m-1)*(len(g)-1)/(len(g)-np.linalg.matrix_rank(X)))
    return [b[1],*list(b[1]+np.array([-1,1])*t.ppf(.975,m-1)*se)]
results=[]
parts=[]
for (measure,calendar),g in w.groupby(['measure','calendar']):
    s=g[g.pupils_early>0].copy()
    s['gain']=(s.completion_early>0).astype(int)
    s['net']=s.pupils_late-s.agecount_late
    s['start']=s.completion2
    s['start']=s.start.where(s.start>0)
    s['end']=s.completion3
    s['pipeline']=100*np.log(s.end/s.start)/s.v
    s['residual']=s.net-s.pipeline
    s['predicted']=s.agecount_late+s.pipeline
    s['population_count']=s.roll2*(s.age3/s.age2-1)
    s['completion_count']=s.roll2*s.age3/s.age2*(s.end/s.start-1)
    s['other_count']=s.roll3-s.roll2-s.population_count-s.completion_count
    assert ((s.net>1e-9)==(s.rate_late>1e-9)).all()
    parts.append(s)
    for label,y,extra in [('base',100*(s.pupils_late>0),[]),('early_pop',100*(s.pupils_late>0),['agecount_early']),('both_pop',100*(s.pupils_late>0),['agecount_early','agecount_late']),('net',100*(s.net>1e-9),['agecount_early']),('pop',100*(s.agecount_late>0),[]),('fixed_transition',100*(s.predicted>0),[]),('total_growth',s.pupils_late,[]),('pop_growth',s.agecount_late,[]),('net_growth',s.net,[]),('pipeline_growth',s.pipeline,[]),('other_growth',s.residual,[])]:
        a=s[y.notna()]
        results.append([measure,calendar,label,len(a),a.iso.nunique(),*effect(a,y.loc[a.index],extra)])
    # A separate decomposition of the earlier and later periods
    # uses the completion rate at the start of each period.
    for label in ['early','late']:
        c=s.completion0 if label=='early' else s.start
        d=s['completion_'+label]
        u=s.u if label=='early' else s.v
        s[label+'_completion_log']=100*np.log((c+d*u)/c)/u
    parts[-1]=s
p=pd.concat(parts)
p.to_csv('population_windows.csv',index=False)
r=pd.DataFrame(results,columns=['measure','calendar','test','n','countries','estimate','lo','hi'])
r.to_csv('population_results.csv',index=False)
print(r.query("measure=='survey' and calendar=='disjoint'").round(2).to_string(index=False))
print(r.query("test in ['base','both_pop','net'] and calendar=='disjoint'").round(2))
print(p.query("measure=='survey' and calendar=='disjoint'").groupby('gain')[['pupils_late','agecount_late','pipeline','residual']].mean())
