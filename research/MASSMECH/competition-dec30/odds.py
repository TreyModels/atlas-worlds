"""Fixed DHS windows. Annual log odds, mean of group log odds.
Primary: half-count correction at every date. Sensitivities: finite cells
only, or common 0.5% boundary. Compare fixed point exposure with log odds.
"""
import pandas as pd
import numpy as np
from pathlib import Path
from scipy.stats import t
from scipy.special import logit
import hashlib
path=Path.home()/'overnight-research-local/upper-secondary-mechanisms-dec26/wide_apr2026.csv'
assert hashlib.sha256(path.read_bytes()).hexdigest()=='0743ca6887a7f4e2e70cb199b4e389e170257817bdca6635cd71c099b6e61798'
levels={'primary':'comp_prim_1524','lower':'comp_lowsec_1524','upper':'comp_upsec_2029','two':'comp_higher_2yrs_2529','four':'comp_higher_4yrs_2529'}
d=pd.read_csv(path,encoding='latin1',usecols=['survey','iso_code','year','wealth','category']+[v+s for v in levels.values() for s in ['_m','_no']],low_memory=False)
d=d.query("category=='Wealth' and survey=='DHS'").copy()
d['q']=d.wealth.str[-1].astype(int)
d=d.set_index(['iso_code','year','q'])
w=pd.read_csv('next_windows.csv').query("survey=='DHS'")
out=[]
details=[]
for pair,g in w.groupby('pair'):
    g=g.reset_index(drop=True)
    def cells(stage):
        v=levels[stage]
        return np.array([[[d.loc[(i,yr,q),[v+'_m',v+'_no']].values.astype(float) for q in range(1,6)] for yr in dates] for i,dates in zip(g.iso,g[['year_pre','year_post','end_post']].values)])
    L,H=map(cells,pair.split('-'))
    assert np.allclose(H[:,0,4,0]*10,g.own_high_pre)
    assert np.allclose(L[:,0,:3,0].mean(1)*10,g.bottom_low_pre)
    a=g.duration_low_pre.values[:,None]
    b=g.duration_low_post.values[:,None]
    for mode in ['half','finite','clip']:
        def transform(z):
            p,n=z[:,:, :,0],z[:,:,:,1]
            if mode=='half':p=(p*n+.5)/(n+1)
            if mode=='clip':p=p.clip(.005,.995)
            with np.errstate(divide='ignore'):return logit(p)
        l,h=map(transform,[L,H])
        with np.errstate(invalid='ignore'):
            gain=(l[:,1]-l[:,0])/a
            accel=(h[:,2]-h[:,1])/b-(h[:,1]-h[:,0])/a
            catch=gain[:,:3].mean(1)-gain[:,4]
        for exposure,x in [('odds',catch),('points',g.catch_low_pre.values)]:
            for j in range(5):
                y=accel[:,j]
                ok=np.isfinite(x)&np.isfinite(y)
                if mode=='half':
                    for i,row in g.iterrows():
                        details.append([pair,row.iso,row.year_pre,row.year_post,row.end_post,exposure,j+1,x[i],y[i]])
                for spec in ['adjusted','raw']:
                    X=np.column_stack([np.ones(len(g)),x,g[['bottom_low_pre','own_low_pre','own_high_pre','year_pre','duration_low_pre','duration_low_post']]])
                    if spec=='raw':X=X[:,:2]
                    X=X[ok]
                    n,k=X.shape
                    ids=g.iso[ok].values
                    m=len(set(ids))
                    if m<8 or np.linalg.matrix_rank(X)<k:continue
                    inv=np.linalg.pinv(X)
                    beta=inv@y[ok]
                    scores=pd.Series(inv[1]*(y[ok]-X@beta)).groupby(ids).sum()
                    se=np.sqrt((scores**2).sum()*m/(m-1)*(n-1)/(n-k))
                    lo,hi=beta[1]+np.array([-1,1])*t.ppf(.975,m-1)*se
                    out.append(dict(pair=pair,mode=mode,exposure=exposure,q=j+1,spec=spec,n=n,countries=m,slope=beta[1],lo=lo,hi=hi,p=2*t.sf(abs(beta[1]/se),m-1)))
f=pd.DataFrame(out)
for _,s in f.groupby(['mode','exposure','spec']):
    p=s.p.sort_values()
    f.loc[p.index,'holm']=(p*np.arange(len(p),0,-1)).cummax().clip(upper=1)
f.to_csv('odds_results.csv',index=False)
pd.DataFrame(details,columns='pair iso first middle last exposure quintile catchup acceleration'.split()).to_csv('odds_windows.csv',index=False)
print(f.query("mode=='half' and spec=='adjusted' and exposure=='odds'").round(3).to_string(index=False))
print(f.query("spec=='adjusted'").groupby(['mode','exposure']).agg({'holm':'min','n':'min'}))
