"""Check original shares, minimum possible BH, and simulated t against explicit regressions."""
from replay import *
from scipy.stats import false_discovery_control
check=pd.read_csv('validation.csv')
for key in ['share','p']:
    assert np.allclose(check['observed_'+key],check['archive_'+key],atol=1e-12,rtol=0)
a=pd.read_csv('archive.csv').query('trend==0').copy()
a.loc[(a.x=='sec')&(a.y=='gdppc_log'),'both_emp_p_up']=1/401
print('Best possible adjusted p at fixed background',false_discovery_control(a.both_emp_p_up).min())
for tr,trans in [(False,False),(True,False),(False,True)]:
    info=setup(tr,trans)
    for ids in [np.arange(C),np.where(M[0,0])[0],np.where(M[37,24])[0]]:
        res=fit(info,ids)
        if res is None:continue
        mask=np.isin(ix,ids)&(N[ix]>=(4 if tr else 1))
        groups=ix[mask]
        G=len(np.unique(groups))
        x=np.column_stack([project(z,tr)[mask] for z in (X[:,:3] if trans else X).T])
        rank=np.linalg.matrix_rank(x)+G*(1+int(tr))
        n=len(x)
        w=np.linalg.pinv(x)[0]
        for j in range(7):
            y=project(nuis+eps*W[ix,17]+sigs[:,j],tr)[mask]
            b=np.linalg.lstsq(x,y,rcond=None)[0]
            se=np.linalg.norm(np.bincount(groups,w*(y-x@b)))
            if not trans:se*=np.sqrt(G/(G-1)*(n-1)/(n-rank))
            assert np.isclose(b[0]/se/(1.96 if trans else crit[G]),res[1+R*j+17],rtol=1e-6)
print('Verified archive and direct fits')
