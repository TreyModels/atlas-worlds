"""Check the saved holdout predictions against the original series and model weights."""
from train import inputs,root,predict
import numpy as np
import pandas as pd

def check(mode):
    x,y,lag,h,first,cutoff,test_start,test_end,recent=inputs(mode)
    t=pd.read_csv(root/f'{mode}_predictions.csv.gz').set_index(['code','year'])
    assert not t.reset_index().duplicated(['code','year','outcome']).any()
    assert t.index.get_level_values('year').to_series().between(test_start,test_end).all()
    assert t.reset_index().groupby('code').fold.nunique().eq(1).all()
    for name,rows in t.groupby('outcome'):
        assert np.allclose(y.loc[rows.index,name],rows.actual,atol=1e-6)
        assert np.allclose(lag.loc[rows.index,name].fillna(0),rows.drift,atol=1e-6)
    for fold in range(5):
        block=t[t.fold.eq(fold)]
        loc=block.index.unique()
        for model in ['long','recent']:
            with np.load(root/f'{mode}_{model}_{fold}.npz',allow_pickle=False) as weights:
                values=x.loc[loc,weights['names'].tolist()].to_numpy(float)
                z=np.clip((values-weights['mean'])/weights['sd'],-5,5)
                z=np.column_stack([np.nan_to_num(z),np.isnan(z)[:,weights['mask']]])
                result=predict(z,[weights[f'w{i}'] for i in range(4)])*weights['scale']+weights['loc']
                results=pd.DataFrame(result,index=loc,columns=weights['targets'])
                for name,q in block.groupby('outcome'):
                    assert np.allclose(results.loc[q.index,name],q[model],atol=1e-6)
    print(mode,len(t),len(t.outcome.unique()),'predictions verified')

if __name__=='__main__':
    for mode in ['annual','historical']:check(mode)
    p=pd.read_csv(root/'panel.csv.gz')
    assert not p.duplicated(['code','year']).any()
    assert 'USA' not in set(p.code)
    assert p.code.nunique()==216
    coverage=pd.read_csv(root/'coverage.csv')
    assert set(coverage.series)==set(p.columns)-{'code','year'}
    for row in coverage.itertuples():
        q=p.loc[p[row.series].notna(),['code','year']]
        assert (q.year.min(),q.year.max(),len(q),q.code.nunique())==(row.first,row.last,row.n,row.countries)
    print('All series counts and dates verified')
