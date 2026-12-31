import pandas as pd, numpy as np
from scipy.stats import t

r=pd.read_csv('windows.csv.gz')
rows=[]
for (school,h,cut),g in r[r.lmic].groupby(['school','horizon','cut']):
    g=g[g['first']|(~g.event & (g.gain<=cut/2))].copy()
    g=g[g.groupby('year').event.transform('nunique')==2]
    g['f']=g.event.astype(int)
    for k in ['admin','relative','education','clerks','all_jobs']:
        a=g.dropna(subset=[k+'_before','sector','income']).copy()
        if a.f.sum()<6:continue
        a['weight']=1/a.groupby('code').code.transform('size')
        x=pd.concat([a[['f','level','previous','income','sector']],pd.get_dummies(a.year),pd.get_dummies(a['class'],drop_first=True)],axis=1).to_numpy(float)
        w=a.weight.to_numpy()**.5
        x=x*w[:,None]
        y=a[k+'_before'].to_numpy()*w
        rank=np.linalg.matrix_rank(x)
        if len(a)-rank<10 or rank<np.linalg.matrix_rank(x[:,1:])+1:continue
        inv=np.linalg.pinv(x)
        beta=inv@y
        v=pd.Series(inv[0]*(y-x@beta),index=a.index).groupby(a.code).sum()
        n=len(v)
        se=np.sqrt((v**2).sum()*n/(n-1)*(len(a)-1)/(len(a)-rank))
        width=se*t.ppf(.975,n-1)
        rows.append(dict(school=school,horizon=h,cut=cut,outcome=k,n=a.f.sum(),controls=a.loc[a.f==0,'code'].nunique(),gap=beta[0],lo=beta[0]-width,hi=beta[0]+width,p=2*t.sf(abs(beta[0]/se),n-1)))
s=pd.DataFrame(rows)
ix=np.argsort(s.p.to_numpy())
s['holm']=np.minimum(1,np.maximum.accumulate(s.p.to_numpy()[ix]*np.arange(len(s),0,-1)))[np.argsort(ix)]
s.to_csv('adjusted.csv',index=False)
print(s.query("horizon==5 and cut==10 and outcome in ['admin','relative']").round(2).to_string(index=False))
print(s.query("school=='upper_gross' and outcome in ['admin','relative']").round(2).to_string(index=False))
print(s.holm.min())
a=r.query('first and lmic and horizon==5 and cut==10')
print(a.groupby('school')[['admin_before','relative_before','sector_jobs_before','education_before','clerks_before']].median().round(2))
