"""Independent direct least-squares checks of both directions, intervals and draw support."""
from pathlib import Path
import numpy as np
import pandas as pd
from scipy.stats import t

here=Path(__file__).resolve().parent
src=pd.read_csv(here/'source.csv.gz').set_index(['code','year'])
windows=pd.read_csv(here/'windows.csv.gz')
results=pd.read_csv(here/'estimates.csv')
old=pd.read_csv(here.parent/'direction-111/original_windows.csv')
old_index=pd.MultiIndex.from_frame(old[['code','anchor']])
fields={'stock':['upper_roll','tertiary_roll'],'flow':['grad','entrant'],
        'direct_access':['eligible_grad','eu_entrant'],'eu_all':['eu_grad','eu_entrant']}
def idx(d):return pd.MultiIndex.from_frame(d[['code','anchor']]).sort_values()
for key,cols in fields.items():
    f=np.load(here/'draws'/(key+'.npz'))
    y=f['years'];c=f['codes'];seg=f['segment'];paths=f['log_counts'];obs=f['reported']
    for j,var in enumerate(cols):
        raw=src[var].unstack().reindex(index=c,columns=y).to_numpy()
        assert np.allclose(paths[:,:,j][obs[:,:,j]],np.log(raw[obs[:,:,j],None]),atol=2e-6)
        for i in range(len(c)):
            valid=obs[i].all(axis=1)
            for regime in np.unique(seg[i]):
                bounds=np.flatnonzero(valid&(seg[i]==regime))
                filled=np.flatnonzero(np.isfinite(paths[i,:,j,0])&~obs[i,:,j]&(seg[i]==regime))
                if len(filled):assert bounds[0]<min(filled)<=max(filled)<bounds[-1]
for key in ['stock','flow','stock_official','flow_official']:
    g=windows[windows.pair.eq(key)]
    if not g[g.test.eq('original_anchors')].empty:assert idx(g[g.test.eq('original_anchors')]).isin(old_index).all()
    assert idx(g[g.test.eq('start_plus_0')]).equals(idx(g[g.test.eq('start_plus_2')]))
    assert idx(g[g.test.eq('start_plus_0')]).equals(idx(g[g.test.eq('start_plus_1')]))
    s=g[g.test.eq('all')].reset_index(drop=True)
    f=np.load(here/'draws'/(key.split('_')[0]+'.npz'));a=f['log_counts'];year=f['years'];cc=f['codes']
    c=pd.Index(cc).get_indexer(s.code);ix=pd.Index(year).get_indexer(s.anchor);n=len(s)
    by,gp=pd.factorize(s.code);ng=len(gp)
    fp=pd.get_dummies(s[['code','anchor']].astype(str),drop_first=True,dtype=float)
    cols=['upper_age','tertiary_age'] if not key.endswith('official') else ['upper_age_official','tertiary_age_official']
    pop=[np.log(src.loc[pd.MultiIndex.from_arrays([s.code,s.anchor+offset]),cols].to_numpy())*100 for offset in [-3,0,3]]
    fixed=np.column_stack([np.ones(n),fp,pop[1]-pop[0],pop[2]-pop[1]])
    def resid(v,z):return v-z@np.linalg.lstsq(z,v,rcond=None)[0]
    k=np.linalg.matrix_rank(fixed);components=[]
    for j in range(2):
        vals=[100*a[c,ix+o,j,:].astype(float) for o in [-3,0,3]]
        components.append([resid(v,fixed) for v in [vals[0],vals[1]-vals[0],vals[2]-vals[1]]])
    for j,dr in enumerate(['lower_first','higher_first']):
        slopes=[];variances=[]
        for m in range(100):
            start,predictor,_=[v[:,m] for v in components[j]]
            other,previous,target=[v[:,m] for v in components[1-j]]
            X=np.column_stack([predictor,start,other,previous])
            b=np.linalg.lstsq(X,target,rcond=None)[0]
            residual=target-X@b
            influence=X@np.linalg.pinv(X.T@X)[:,0]
            scores=np.bincount(by,weights=influence*residual)
            variances.append(scores@scores*ng/(ng-1)*(n-1)/(n-k-np.linalg.matrix_rank(X)))
            slopes.append(b[0])
        beta=np.mean(slopes);between=1.01*np.var(slopes,ddof=1)
        total=between+np.mean(variances);frac=between/total
        df=1/(frac**2/99+(ng+2)/((ng-1)*ng*(1-frac)))
        half=t.ppf(.975,df)*np.sqrt(total)
        q=results[(results.pair==key)&(results.test=='all')&(results.direction==dr)].iloc[0]
        assert np.allclose(100*np.expm1(np.log(1.1)*np.array([beta,beta-half,beta+half])),[q.percent,q.low,q.high],atol=1e-6)
for family in ['shared_flow_stock','one_year_shared']:
    assert idx(windows.query("pair=='stock_official' and test==@family")).equals(idx(windows.query("pair=='flow_official' and test==@family")))
print('Verified measured cells, bounded fills, paired windows and eight directional slopes with their pooled system-clustered intervals.')
