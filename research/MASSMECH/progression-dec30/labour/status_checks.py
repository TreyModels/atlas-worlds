import numpy as np,pandas as pd
from scipy.stats import t
w=pd.read_csv('status_windows.csv')
rows=[]
for (age,k,kind),g in w.query("horizon==3 and type in ['self','informal','nonemployee']").groupby(['age','level','type']):
 for sample,s in [('all',g),('stable',g[g.dx.abs()<=10]),('no_GNB',g[g.iso!='GNB'])]:
    # Exact midpoint identity: incidence = employment rate * share / 100.
    # Fix the regressors for all components so the slopes sum exactly.
    x=np.column_stack([np.ones(len(s)),s.dx/10,s.year-2010,s.x0,s.incidence0])
    weights=1/s.groupby('iso').iso.transform('size').values
    inv=np.linalg.pinv(x*np.sqrt(weights[:,None]))*np.sqrt(weights)
    share=(s.share1-s.share0)*(s.emp0+s.emp1)/200
    emp=(s.emp1-s.emp0)*(s.share0+s.share1)/200
    y=s.incidence1-s.incidence0
    assert np.allclose(y,share+emp)
    n,kx=x.shape
    m=s.iso.nunique()
    for label,dy in [('incidence',y),('mix',share),('employment',emp),('other',s.other1-s.other0)]:
        beta=inv@dy
        scores=pd.Series(inv[1]*(dy.values-x@beta)).groupby(s.iso.values).sum()
        se=np.sqrt((scores**2).sum()*m/(m-1)*(n-1)/(n-kx))
        h=t.ppf(.975,m-1)*se
        rows.append(dict(age=age,level=k,type=kind,sample=sample,component=label,n=n,countries=m,slope=beta[1],lo=beta[1]-h,hi=beta[1]+h,p=2*t.sf(abs(beta[1]/se),m-1)))
f=pd.DataFrame(rows)
for _,g in f.query("sample=='all' and component=='incidence' and (type=='informal' or (type=='self' and age=='YGE15') or (type=='nonemployee' and age=='Y25-54'))").groupby('sample'):
    p=g.p.sort_values()
    f.loc[p.index,'holm']=(p*np.arange(len(p),0,-1)).cummax().clip(upper=1)
f.to_csv('status_checks.csv',index=False)
print(f.query("sample=='all' and (type=='informal' or (type=='self' and age=='YGE15') or (type=='nonemployee' and age=='Y25-54'))").pivot(index=['age','type','level'],columns='component',values='slope').round(2))
print(f.query("holm==holm")[['age','type','level','slope','p','holm']].round(3))
print(f.query("sample=='no_GNB' and age=='Y25-54' and type=='nonemployee' and component=='incidence'").round(2))
