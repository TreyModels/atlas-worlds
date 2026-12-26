"""Check matched rosters, reported observations, and both two-way slopes by direct OLS."""
from pathlib import Path
import numpy as np
import pandas as pd
from scipy.stats import t

here=Path(__file__).resolve().parent
src=pd.read_csv(here/'source.csv.gz').set_index(['code','year']).sort_index()
roster=pd.read_csv(here/'original_windows.csv')
sup=pd.read_csv(here/'support.csv.gz')
out=pd.read_csv(here/'estimates.csv')
a=np.load(here.parent/'observed-audit/draws/primary-gross-intake.npz')
assert not roster.duplicated().any() and len(roster)==1275 and roster.code.nunique()==111
for test in ['roll','staff']:
    seq=[sup[sup.test.eq(test+suffix)][['code','anchor']].reset_index(drop=True)
         for suffix in ['_gap_same_anchors','_gap']]
    assert seq[0].equals(seq[1])
    three=[sup[sup.test.eq(f'{test}_three_start_dates_{j}')][['code','anchor']].reset_index(drop=True) for j in range(3)]
    assert three[0].equals(three[1]) and three[0].equals(three[2])
for name,target in [('staff','lower_staff'),('intake_age_only','primary_intake'),('completion','primary_survey')]:
    f=np.load(here/'draws'/f'{name}.npz')
    xy=src[target].unstack('year').reindex(index=f['codes'],columns=f['years']).values
    mask=f['reported']
    assert np.allclose(f['values'][mask],xy[mask,None],rtol=1e-6)
for test,field in [('roll','lower_roll'),('staff','lower_staff')]:
    s=sup[sup.test.eq(test)].reset_index(drop=True)
    ci=pd.Index(a['codes']).get_indexer(s.code)
    ti=pd.Index(a['years']).get_indexer(s.anchor)
    logs=[];pri=[]
    for j in [-3,0,3]:
        index=pd.MultiIndex.from_arrays([s.code,s.anchor+j],names=['code','year'])
        v=src.loc[index,[field,'primary_age','lower_age']].to_numpy()
        logs.append(100*np.log(v));pri.append(100*np.log(a['values'][ci,ti+j,:].astype(float)*v[:,1,None]/100))
    early,anchor,late=logs
    # Independent FWL decomposition. Country and year effects are fitted using direct least squares.
    fixed=np.column_stack([np.ones(len(s)),pd.get_dummies(s[['code','anchor']].astype(str),drop_first=True),
                           (anchor-early)[:,1:],(late-anchor)[:,1:]]).astype(float)
    n=len(s);codes,groups=pd.factorize(s.code);g=len(groups);rank=np.linalg.matrix_rank(fixed)
    def partial(v):
        return v-fixed@np.linalg.lstsq(fixed,v,rcond=None)[0]
    ap,ax,ay=map(partial,[pri[0],pri[1]-pri[0],pri[2]-pri[1]])
    sp,sx,sy=map(partial,[early[:,0],anchor[:,0]-early[:,0],late[:,0]-anchor[:,0]])
    for direction in ['primary_first','secondary_first']:
        bs=[];vs=[]
        for m in range(100):
            if direction=='primary_first': x,y,prior=ax[:,m],sy,sx
            else: x,y,prior=sx,ay[:,m],ax[:,m]
            X=np.column_stack([ap[:,m],sp,prior,x])
            b=np.linalg.lstsq(X,y,rcond=None)[0]
            w=X@np.linalg.inv(X.T@X)[:,-1]
            scores=np.bincount(codes,weights=w*(y-X@b))
            vs.append((scores@scores)*g/(g-1)*(n-1)/(n-rank-4))
            bs.append(b[-1])
        b=np.mean(bs);between=np.var(bs,ddof=1)*1.01;total=between+np.mean(vs)
        frac=between/total
        df=1/(frac**2/99+1/((g-1)*g/(g+2)*(1-frac)))
        h=t.ppf(.975,df)*np.sqrt(total)
        check=100*np.expm1(np.log(1.1)*np.array([b,b-h,b+h]))
        ref=out[out.test.eq(test)&out.direction.eq(direction)].iloc[0]
        assert np.allclose(check,[ref.effect,ref.low,ref.high],atol=1e-6)
print('Verified both directions for rolls and teachers over all 100 draws, pooled intervals, source flags and aligned timing samples.')
