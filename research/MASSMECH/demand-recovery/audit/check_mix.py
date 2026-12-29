"""Independent checks from raw decision columns. No imports from the model."""
from pathlib import Path
import pandas as pd
import numpy as np
base=Path(__file__).resolve().parent
d=pd.read_csv(base/'mixed_predictions.csv.gz')
s=pd.read_csv(base/'mixed_scores.csv')
assert len(s)==54 and len(d)==37632
truth=d[['world','initial','later']].drop_duplicates()
assert len(truth)==3136 and truth.world.is_unique and truth.groupby(['initial','later']).size().eq(64).all()
assert d[['distinct_margin','matched_margin']].ne(0).all().all()
for r in s.itertuples():
    x=d[(d.stage==r.stage)&(d.report==r.report)].copy()
    if r.period!='both':
        x=x[x.period==r.period]
    x['target']=np.where(x.period=='initial',x.initial,x.later)
    if r.task!='seven':
        x=x[x.target.isin({'family':[0],'state':[1],'two':[0,1]}[r.task])]
    for k in ['distinct','matched']:
        pred=x[k] if r.task=='seven' else np.where(x[k+'_margin']>0,0,1)
        x[k]=(pred==x.target).astype(int)
    w=x.groupby(['world','initial','later'])[['distinct','matched']].min()
    w['diff']=w.matched-w.distinct
    grouped=w.groupby(level=['initial','later'])
    assert len(w)==r.n and grouped.size().eq(64).all()
    se=np.sqrt(grouped.var().sum()/64)/len(grouped)
    np.testing.assert_allclose(w.mean().values,[r.distinct,r.matched,r.matched_minus_distinct],atol=1e-9,rtol=0)
    np.testing.assert_allclose(se.values,[r.se_distinct,r.se_matched,r.paired_mcse],atol=1e-9,rtol=0)
    if r.task=='seven' and r.period!='both':
        for k in ['distinct','matched']:
            actual=x.groupby('target')[k].mean().to_numpy()
            frame=pd.read_csv(base/'mixed_confusion.csv')
            z=frame[(frame.stage==r.stage)&(frame.report==r.report)&(frame.period==r.period)&(frame.training==k)]
            np.testing.assert_allclose(actual,z.recall.values,rtol=0,atol=1e-9)
print('Matched the 54 fresh comparisons, their error estimates and all 168 recall estimates.')
