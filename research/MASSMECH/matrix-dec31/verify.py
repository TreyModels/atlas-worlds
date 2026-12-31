import pandas as pd
import numpy as np
import base64,gzip,json,re
from pathlib import Path
m=pd.read_csv('matrix.csv.gz')
assert not m.duplicated(['exposure','outcome','scope','design']).any()
assert (m.treated>=5).all() and (m.controls>=5).all()
assert np.allclose(m.did,m.post_gap-m.pre_gap,atol=.0002)
assert np.allclose(m.did,m.treated_post-m.treated_pre-m.control_post+m.control_pre,atol=.0002)
assert m.query("exposure=='aid_positive'").empty
assert (m.dropna(subset=['p']).q>=m.dropna(subset=['p']).p-.000001).all()
assert m.query("scope=='all' and design=='concurrent'").shape[0]==15801
for name in ['events','aid_audit','cohorts','pause_did','checks','trajectories']:
    d=pd.read_csv(name+'.csv')
    assert np.allclose(d.change_gap,d.post_gap-d.pre_gap)
    assert np.allclose(d.change_gap,d.treated_change-d.control_change)
    print(name,len(d))
h=pd.read_csv('histories.csv')
assert h.treated.sum()==197
assert h.query('treated and post_roll>0').shape[0]==122
d=pd.read_csv('decomposition.csv')
assert np.allclose(d.roll,d.age+d.completion+d.residual)
r=d.query("group=='pause' and sample=='growth' and series=='aligned' and direction=='shrinking'").iloc[0]
assert (r.windows,r.covers,r.predicted_up)==(28,1,14)
payload=re.search("atob\\('([^']+)'",Path('matrix.html').read_text()).group(1)
assert len(json.loads(gzip.decompress(base64.b64decode(payload))))==len(m)
print('Verified',len(m),'matrix rows')
