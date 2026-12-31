"""Document the budget correction and the scope of earlier network fits."""
import pandas as pd
from pathlib import Path
import numpy as np
root=Path(__file__).resolve().parent
p=pd.read_csv(root/'panel.csv.gz').set_index(['code','year'])
assert p.finance_b_educ.notna().sum()==524
assert p.finance_b_wages_educ.notna().sum()==500
assert p.filter(regex='^finance_').max().max()<=100
assert p.filter(regex='^finance_').min().min()>=0
old=root.parent/'neural'
if (old/'panel.csv.gz').exists():
    historical=pd.read_csv(old/'panel.csv.gz').filter(regex='^finance_b_')
    assert historical.count().max()<30
    for f in old.glob('*.npz'):
        with np.load(f) as m:
            assert not any('finance_b_' in name for name in m['names'])
            assert not any('finance_b_' in name for name in m['targets'])
    print('Earlier finance columns excluded by input and outcome coverage rules.')
for name in ['annual','historical']:
    for f in root.glob(name+'_*_*.npz'):
        with np.load(f) as m:
            if name=='annual':assert 'finance_b_educ' in m['names']
            assert len(m['targets'])==m['w3'].size
print('Account shares and network inputs verified.')
