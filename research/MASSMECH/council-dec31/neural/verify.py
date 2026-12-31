"""Verify released weights and the error tables against the frozen inputs."""
from predict import forecast
from model import *
import hashlib
def check():
    p=pd.read_csv(root/'panel.csv.gz')
    assert not p.duplicated(['code','year']).any()
    assert len(p)==5832
    assert 'USA' not in p.code.values
    for h in (3,5):
        f=forecast('CHN',2024,h)
        assert np.isfinite(f.change).all()
        data=pd.read_csv(root/f'predictions_{h}.csv.gz')
        assert not data.duplicated(['split','outcome','code','year']).any()
        labels=p.set_index(['code','year'])
        for name,z in data.groupby('outcome'):
            data0=labels[name].reindex(pd.MultiIndex.from_arrays([z.code,z.year]))
            data1=labels[name].reindex(pd.MultiIndex.from_arrays([z.code,z.year+h]))
            assert np.allclose(z.actual,data1.to_numpy()-data0.to_numpy(),atol=1e-5)
        for key,frame in [('scores',data),('compact_scores',data.assign(network=data.compact))]:
            expected=pd.read_csv(root/f'{key}_{h}.csv')
            calculated=evaluate(frame)
            for col in ['network','flat','ridge','drift','network_rmse']:
                assert np.allclose(calculated[col],expected[col],atol=1e-5)
        print(h,'years',len(data),'predictions checked')
    data=pd.read_csv(root/'transfer_predictions.csv.gz')
    assert data.year.between(2017,2021).all()
    expected=pd.read_csv(root/'transfer.csv')
    assert np.allclose(evaluate(data).network,expected.network,atol=1e-5)
    print('joint holdout',len(data),'predictions checked')
    for name in ['compact_3.npz','compact_5.npz','network_3.npz','network_5.npz']:
        with np.load(root/name,allow_pickle=False) as model:
            assert len(model['targets'])==61
            assert len(model['names'])==len(model['mean'])
            assert model['w0'].shape[0]==len(model['names'])+model['mask'].sum()
    print('weights verified')
if __name__=='__main__':check()
