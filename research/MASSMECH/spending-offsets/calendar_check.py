"""Post hoc direction checks using equal-country, equal-cut-status weights."""
import numpy as np
import pandas as pd
from offsets import ROOT, STAGES, save, windows
def fit(d, dates=True):
    d=d[d.groupby('code').cut.transform('nunique')==2]
    scale=np.sqrt(.5/d.groupby(['code','cut']).cut.transform('size').to_numpy())
    y=100*d.rise.to_numpy()*scale
    X=[d.cut.to_numpy(),*pd.get_dummies(d.code,dtype=float).to_numpy().T]
    if dates:
        X+=list(pd.get_dummies(d.start,dtype=float,drop_first=True).to_numpy().T)
    A=np.column_stack(X)*scale[:,None]
    if np.linalg.matrix_rank(A)==np.linalg.matrix_rank(A[:,1:]):
        return np.nan,d.code.nunique(),len(d)
    beta=np.linalg.lstsq(A,y,rcond=None)[0][0]
    return beta,d.code.nunique(),len(d)
def main():
    w=windows(pd.read_csv(ROOT/'matched.csv'),3)
    t=w.merge(w.assign(start=w.start-4),on=['code','stage','start'],
              suffixes=('','_late'),validate='1:1')
    rows=[]
    for s in STAGES:
        for direction in ['simultaneous','forward','reverse']:
            for sample in ['all','through2019','total']:
                q=w if direction=='simultaneous' else t
                a=q[q.stage==s].copy()
                if sample=='through2019':
                    a=a[a['end' if direction=='simultaneous' else 'end_late']<=2019].copy()
                suffix='_total' if sample=='total' else ''
                a['cut']=a['government'+suffix+('_late' if direction=='reverse' else '')]<0
                a['rise']=a['household'+suffix+('_late' if direction=='forward' else '')]>0
                raw,n,r=fit(a,False)
                adjusted,_,_=fit(a)
                omit=[fit(a[a.start!=j])[0] for j in a.start.unique()]
                rows.append(dict(stage=s,timing=direction,sample=sample,n=n,windows=r,
                    raw_pp=raw,adjusted_pp=adjusted,omit_year_min=min(omit),omit_year_max=max(omit)))
    d=pd.DataFrame(rows)
    ref=pd.read_csv(ROOT/'tests.csv').merge(d[d['sample']=='all'],on=['stage','timing'],validate='1:1')
    assert len(ref)==9 and np.allclose(ref.raw_pp,ref.diff_pp,atol=1e-8,rtol=0)
    save(d,'calendar_check')
if __name__=='__main__': main()
