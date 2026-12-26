"""Check source preservation, temporal matching, GDP-free demographic coding and comparison counts."""
from pathlib import Path
import numpy as np
import pandas as pd
root=Path(__file__).resolve().parent;fig=root.parents[1]
for f in root.glob('*.npz'):
    lower=f.stem.startswith('primary_lower')
    src=pd.read_csv(fig/('direction-111' if lower else 'upper-tertiary-direction')/'source.csv.gz').set_index(['code','year'])
    a=np.load(f)
    orig=src.reindex(pd.MultiIndex.from_product([a['codes'],a['years']]))[list(a['fields'])].to_numpy(float)
    ok=(orig>0)&np.isfinite(orig)
    assert np.array_equal(a['reported'].reshape(ok.shape),ok)
    values=a['log_values'].reshape(len(orig),4,100)
    assert np.allclose(values[ok],np.log(orig[ok,None]),atol=2e-6)
    assert np.isfinite(values[ok]).all() and np.isfinite(values).any(2).sum()>=ok.sum()
d=pd.read_csv(root/'results.csv')
for _,g in d.groupby(['model','mode','shift']):
    assert set(g.direction)=={'higher_first','lower_first'} and g.systems.nunique()==g.windows.nunique()==1
for _,g in d.query("mode=='joint_common'").groupby(['model','direction']):
    assert g.windows.nunique()==g.systems.nunique()==1
assert len(d)==96 and np.isfinite(d.p).all()
