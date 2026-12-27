"""Check frozen block counts, hit labels and both exported confusion tables."""
from pathlib import Path
import pandas as pd

here=Path(__file__).resolve().parent
d=pd.read_csv(here/'calls.csv')
assert not d.duplicated(['coverage','world','seed','arm']).any()
assert set(d.prediction)<=set(['neither','state','household','both','unclassified'])
assert d.hit.equals((d.arm.replace({'outsider':'neither'})==d.prediction).rename('hit'))
for coverage,g in d.groupby('coverage'):
    main=g[g.arm!='outsider']
    assert len(main)==120 and g[g.arm=='outsider'].shape[0]==12
    assert main.groupby(['world','seed']).arm.nunique().eq(4).all()
    assert main.groupby(['world','seed']).calendar.nunique().eq(1).all()
    assert main.groupby('arm').size().eq(30).all()
counts=d.groupby(['coverage','arm','prediction']).size().rename('cases').reset_index()
pd.testing.assert_frame_equal(counts,pd.read_csv(here/'confusions.csv'))
