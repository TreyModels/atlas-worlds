"""Independent arithmetic and forecast calendar checks on the portable tables."""
from design import *
import hashlib
for row in (D/'LOCK.sha256').read_text().splitlines():
    h,f=row.split('  ')
    assert hashlib.sha256((D/f).read_bytes()).hexdigest()==h
raw=pd.read_csv(D/'data/aggregate.csv.gz',low_memory=False)
assert (raw.fold==raw.code.apply(lambda v:int(hashlib.sha256(v.encode()).hexdigest(),16)%5)).all()
raw['rate']=100*raw.roll/raw.age
r=raw.set_index(['stage','code','year'])
law=pd.read_csv(D/'data/duration.csv').set_index(['code','year']).years
def close(a,b):np.testing.assert_allclose(a,b,atol=1.e-7,rtol=1.e-7)
sc=read('scores')
pairs=read('contrasts')
for task in ['adoption','expansion','persistence','counts']:
    x=read(task)
    c=read(task+'_calendar')
    assert not x.duplicated(['code','year','stage']).any()
    assert c[c.scored].test_rows.sum()==len(x)
    assert ((c.training_rows[c.scored]>=40)&(c.training_systems[c.scored]>=12)).all()
    assert x.year.min()>=2012
    for row in x.itertuples():
        k=(row.stage,row.code,row.year)
        t=row.year
        if task=='adoption':
            first,during,after=[law[row.code,yr] for yr in [t,t+1,t+2]]
            actual=float((during>=first+1)&(after>=during))
        else:
            z=(row.stage,row.code,t+3)
            delta=r.loc[z,'rate']-r.loc[k,'rate']
            if task=='persistence':
                assert r.loc[k,'rate']>r.loc[(row.stage,row.code,t-3),'rate']
                actual=float(delta>0)
            elif task=='expansion':actual=delta
            else:actual=100*np.log(r.loc[z,'roll']/r.loc[k,'roll'])
        assert abs(row.actual-actual)<1e-6
    for s,g in x.groupby('stage'):
        names=list(sc.columns)[6:]
        d=g[names].sub(g.actual,axis=0)
        if task in ['adoption','persistence']:
            assert g[names].min().min()>=0 and g[names].max().max()<=1
            d=d*d
        else:d=d.abs()
        z=d.groupby(g.code).mean()
        expected=sc[(sc.stage==s)&(sc.task==task)].iloc[0]
        close(z.mean(),expected[names].to_numpy(float))
        assert len(g)==expected.windows and len(z)==expected.systems
        for row in pairs[(pairs.task==task)&(pairs.stage==s)].itertuples():
            close(row.gain,(z[row.reference]-z[row.model]).mean())
assert pairs.low.notna().sum()==77
p=read('pay_windows')
for row in p.itertuples():
    start=(row.stage,row.code,row.year-3)
    end=(row.stage,row.code,row.year)
    close(row.dW,r.loc[end,'W']-r.loc[start,'W'])
    assert r.loc[start,'source']==r.loc[end,'source']
    if row.sustained:
        assert all(r.loc[(row.stage,row.code,j),'W']<=r.loc[start,'W']-5 for j in range(row.year,row.year+4))
for row in read('pay_summary').itertuples():
    q=read('first_pay_cases')
    selected=q[(q.stage==row.stage)&(q.group==row.group)&(q.outcome==row.outcome)]
    assert len(selected)==selected.code.nunique()==row.systems and selected.value.gt(0).sum()==row.up
j=read('law_pairs')
assert (j.control!=j.treated).all()
for row in j.itertuples():
    assert law[row.treated,row.year]>law[row.treated,row.year-1]
    assert law[row.treated,row.year+1]>=law[row.treated,row.year]
    assert r.loc[row.stage,row.treated,row.year-1].region==r.loc[row.stage,row.control,row.year-1].region
a=read('accounting').pivot(index='stage',columns='measure',values='gap')
close(a.nextN-a.nextA,a.log_ratio)
print('Verified design hashes, actual aggregate outcomes, calendar counts, model losses, 77 comparisons, pay histories and matched policy accounting.')
