"""Recalculate scored outcomes, decision counts and discrepancies from the released tables."""
from pathlib import Path
import hashlib
import numpy as np,pandas as pd
D=Path(__file__).resolve().parent
def read(n):return pd.read_csv(D/'results'/(n+'.csv'))
def checkfile(path):
    for line in (D/path).read_text().splitlines():
        digest,name=line.split('  ')
        if path=='design/CODE.sha256' and name=='compare.py': name='design/original/compare.py.txt'
        assert hashlib.sha256((D/name).read_bytes()).hexdigest()==digest,name
for f in ['CODE','PROTOCOL','JOINT','RECOVERY','FIX']:checkfile('design/'+f+'.sha256')
q=pd.read_csv(D/'data/national.csv.gz',low_memory=False)
assert (q.fold==q.code.map(lambda c:int(hashlib.sha256(c.encode()).hexdigest(),16)%5)).all()
q['ratio']=100*q.roll/q.age
q=q.set_index(['code','stage','year'])
def close(a,b):
    np.testing.assert_allclose(a,b,rtol=2e-7,atol=2.e-6)
for prefix in ['','complete_']:
    p=read(prefix+'predictions')
    assert not p.duplicated(['stage','code','year','outcome']).any()
    assert p.year.between(2017,2021).all() and p.fold.isin([3,4]).all()
    if prefix:assert p.complete.all()
    e=p[p.outcome=='E']
    close(e.actual,[q.loc[(r.code,r.stage,r.year+3),'ratio']-q.loc[(r.code,r.stage,r.year),'ratio'] for r in e.itertuples()])
    s=read(prefix+'scores')
    a=read(prefix+'patterns')
    tab=read(prefix+'mae').query("group=='all'")
    draws=pd.read_csv(D/'results'/(prefix+'draws.csv.gz'))
    for row in s[s.floor==.25].itertuples():
        f=a[a.model==row.model]
        assert len(f)==row.test_patterns and f.test_hit.sum()==row.test_hits
        close(np.sqrt(np.mean(f.test_residual_sd_units**2)),row.test_rms)
        z=draws[draws.model==row.model]
        assert z.train_ok.sum()==row.training_pass and (z.train_ok&z.test_ok).sum()==row.joint_pass
        for r in f[f.pattern=='all'].itertuples():
            t=p[(p.outcome==r.outcome)&(p.stage==r.stage)]
            assert len(t)==r.test_rows and t.code.nunique()==r.test_systems
            close(t[row.model].groupby(t.code).mean().mean(),r.test_predicted)
            close(t.actual.groupby(t.code).mean().mean(),r.test_actual)
            error=(t[row.model]-t.actual).abs().groupby(t.code).mean().mean()
            close(error,tab[(tab.stage==r.stage)&(tab.outcome==r.outcome)][row.model].iloc[0])
    for r in read(prefix+'paired').itertuples():
        t=e[e.stage==r.stage]
        err=(t[r.reference]-t.actual).abs()-(t.motor-t.actual).abs()
        dif=err.groupby(t.code).mean()
        close(dif.mean(),r.gain)
        assert (dif>0).sum()==r.wins and (dif<0).sum()==r.losses
d=read('confusion')
for _,g in d.groupby(['condition','truth']):
    assert g.identified.sum()==500 and g.closest.sum()==500
for _,g in read('joint_recovery').groupby(['rule','condition','truth']):
    assert g.alone.sum()+g.none.iloc[0]+g.multiple.iloc[0]==500
for row in read('joint_scores').itertuples():
    t=read('joint_patterns')
    assert ((t[row.model]-t.observed).abs()<=t.margin).sum()==row.centroid_hits
p=read('entry_cases')
assert len(p)==36 and p.code.nunique()==27
for r in read('entry_scores').itertuples():close((p[r.model]-p.actual).abs().groupby(p.code).mean().mean(),r.mae)
p=read('survey_cases')
assert not set(p[p['sample']=='DHS'].code)&set(p[p['sample']=='MICS'].code)
for r in read('survey_scores').itertuples():
    t=p[(p.rule==r.model)&(p.stage==r.stage)&(p['sample']==r.sample)]
    close((t.actual_change-t.predicted_change).abs().mean(),r.mae)
    assert len(t)==r.systems and t.same_direction.sum()==r.hits
p=read('ratios')
close(p.actual,100*(p.roll1/p.age1-p.roll/p.age))
close(p.actual,p.roll_part+p.age_part)
assert len(p)==586 and p.code.nunique()==62
print('Verified source locks, splits, enrolment changes, draw counts, country means, paired gains, simulations, registers, surveys and ratio identities.')
