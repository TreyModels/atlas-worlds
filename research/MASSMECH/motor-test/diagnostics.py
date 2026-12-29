"""Post-run accounting checks. Keep window membership and country weights fixed."""
import numpy as np,pandas as pd
from scipy.stats import t
d=pd.read_csv('aggregate.csv.gz',dtype={'stage':str}).set_index(['stage','code','year'])
r=pd.read_csv('comparison_windows.csv',dtype={'stage':str})
r=r[(r.years==3)&(r.gap==1)&~r.unflagged & r.paired]
def join(q,k,j):
    idx=pd.MultiIndex.from_arrays([q.stage,q.code,q.year+j])
    return d[k].reindex(idx).to_numpy()
rows=[]
for st in ['3','5T8']:
    p=r[(r.stage==st)&(r.outcome=='private')].copy()
    for k in ['public','combined']:
        q=r[(r.stage==st)&(r.outcome==k)]
        assert (p[['code','year','source','x']].values==q[['code','year','source','x']].values).all()
        if k=='public':pub=q.y.to_numpy()
        if k=='combined':assert np.allclose(p.y+pub,q.y.to_numpy(),atol=1.e-6)
    p['narrow']=p.x.lt(0)
    p['more_students']=join(p,'private',4)>join(p,'private',1)
    p['ratio_up']=p.y.gt(0)
    p['both_up']=p.ratio_up & p.more_students
    p['ratio_only']=p.ratio_up & ~p.more_students
    p['public_down_private_up']=p.ratio_up & (pub<0)
    p['both_sectors_up']=p.ratio_up & (pub>0)
    p['net_rise_with_private_up']=p.ratio_up & (p.y+pub>0)
    for k in p.columns[p.columns.get_loc('more_students'):]:
        a=p.groupby(['code','narrow'])[k].mean().unstack()
        diff=a[True]-a[False]
        err=t.ppf(.975,len(diff)-1)*diff.sem()
        rows.append([st,k,len(a),len(p),a[True].mean(),a[False].mean(),diff.mean(),diff.mean()-err,diff.mean()+err])
pd.DataFrame(rows,columns='stage measure systems windows narrow widen diff lo hi'.split()).to_csv('count_check.csv',index=False,float_format='%.5f')
ph=pd.read_csv('ph/ched.csv')
ph['other']=ph['all']-ph.private
ph['private_pct']=100*ph.private/ph['all']
for k in ['private','other','all']:
    ph['growth_pct_'+k]=100*ph[k].pct_change()
ph.drop(columns=['url','as_of']).to_csv('ph/ched_growth.csv',index=False,float_format='%.3f')
