"""Check integrity, closed-form identities and counts in the release."""
from common import D,R,CATS,ST,windows
import hashlib
import pandas as pd
import numpy as np
def check():
    for manifest in ['PLAN.sha256','SHA256SUMS']:
        for line in (D/manifest).read_text().splitlines():
            digest,path=line.split('  ',1)
            assert hashlib.sha256((D/path).read_bytes()).hexdigest()==digest, path
    q=windows()
    assert (len(q),q.code.nunique())==(8184,185)
    p=pd.read_csv(R/'pairs.csv').query("kind=='main'")
    assert (len(p),len(set(p.left)|set(p.right)),p.discordant.sum())==(2701,180,1336)
    assert p.income_multiple.max()<=1.30 and p.abs_ratio_gap.max()<=7.5
    keys=['stage','year','code']
    parts=[]
    for side in ['left','right']:
        y=p[['stage','year',side,'prior',side+'_outcome']].copy()
        y.columns=keys+['prior','outcome']
        parts.append(y)
    obs=pd.concat(parts)
    assert not obs.duplicated(keys).any()
    z=obs.merge(q,on=keys+['prior','outcome'],validate='1:1')
    assert len(z)==5402
    for prior,counts,tots in [('up',[100,213,256,354],[292,522,566,586]),
                             ('flat',[133,145,154,159],[1198,752,378,470]),
                             ('down',[51,44,38,20],[328,136,124,50])]:
        h=z[z.prior==prior]
        assert list(h.groupby('stage').size()[ST])==tots
        assert list(h[h.outcome=='up'].groupby('stage').size()[ST])==counts
    assert z.query("prior=='down' and outcome=='up'").regained.sum()==83
    a=pd.read_csv(R/'adjacent_pairs.csv').query("kind=='main' and stage=='upper' and prior=='flat'")
    assert len(a)==86 and a.hit.isna().sum()==5
    a=a[a.prior_change.notna()]
    assert (len(a),a.hit.sum(),(a.prior_number>0).sum())==(81,64,51)
    a=pd.read_csv(R/'structure_summary.csv').query("stage=='upper' and prior=='flat' and screen=='both_stable'")
    assert (a.pairs.sum(),a.favourable.sum())==(66,53)
    m=pd.read_csv(R/'forecasts_main.csv')
    assert (len(m),m.code.nunique())==(4276,169)
    assert not m.duplicated(keys).any()
    s=pd.read_csv(R/'scores.csv').query("kind=='main'")
    assert (len(s),(s.lo>0).sum(),(s.hi<0).sum())==(40,0,2)
    truth=m.outcome.values[:,None]==np.array(CATS)
    for name in ['base','history','constant']+list(s.model.unique()):
        v=m[[name+'_'+t for t in CATS]].to_numpy()
        assert (v>=0).all()
        np.testing.assert_allclose(v.sum(1),1,atol=1e-9)
        err=pd.Series(((v-truth)**2).sum(1)).groupby([m.stage,m.code]).mean().groupby(level=0).mean()
        expected=s.groupby('stage')[name].first() if name in s.columns else s[s.model==name].set_index('stage').loss
        np.testing.assert_allclose(err[ST],expected[ST],atol=1e-9)
    print('Integrity, matching, headline counts and forecast loss checks passed.')
if __name__=='__main__':check()
