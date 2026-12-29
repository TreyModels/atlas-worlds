"""Independent checks of the event filter, paired trajectories and forecast errors."""
from pathlib import Path
from itertools import product
from hashlib import sha256
import pandas as pd
import numpy as np
D=Path(__file__).resolve().parent
for f in ['simulation','history','countries']:
    key=(D/f/'PROTOCOL.sha256').read_text().split()[0]
    assert sha256((D/f/'PROTOCOL.md').read_bytes()).hexdigest()==key
h=D/'history'
obs=pd.read_csv(h/'series.csv.gz',low_memory=False)
e=pd.read_csv(h/'episodes.csv')
mask=e.query("horizon==5")
expected={}
for (stage,code),g in obs.groupby(['stage','code']):
    records={r.year:r for r in g.fillna({'notes':''}).itertuples()}
    for b in range(1970,2020):
        for j in ['government','household','pay']:
            v=[getattr(records[i],j) if i in records else np.nan for i in range(b,b+7)]
            if not (v[0]>0 and v[4]>=v[0]*1.05 and 0<v[5]<=v[0]*1.05): continue
            for r in ['main','strict','full_reversal']:
                if r!='full_reversal' and v[4]<v[0]*1.1:continue
                if r=='full_reversal' and v[5]>v[0]:continue
                if r=='strict' and not (all(q>v[0] for q in v[1:4]) and 0<v[6]<=1.05*v[0]):continue
                if j=='pay':
                    meta={(records[b+i].source,records[b+i].notes) for i in (range(7) if r=='strict' else (0,4,5))}
                    if len(meta)!=1:continue
                expected.setdefault((j,stage,code,r),b)
assert expected=={(q.indicator,q.stage,q.code,q.rule):q.base_year for q in mask.itertuples()}
assert len(expected)*3==len(e)
for q in pd.read_csv(h/'counts.csv').itertuples():
    t=e[(e.rule==q.rule)&(e.stage==q.stage)&(e.indicator==q.indicator)&(e.horizon==q.horizon)]
    assert len(t)==q.first_episodes
    assert (t.base_year+4+t.horizon<=2024).sum()==q.calendar
    assert ((t.ger_y4>t.ger_y0)&(t.ger_last>t.ger_y4)).sum()==q.ger_further_gain
    assert ((t.roll_y4>t.roll_y0)&(t.roll_last>t.roll_y4)).sum()==q.roll_further_gain
p=pd.read_csv(D/'countries/predictions.csv')
m=p.query("case=='levels' and split=='country_time'")
assert not m.duplicated(['stage','code','origin']).any()
for r in pd.read_csv(D/'countries/paired.csv').query("case=='levels' and split=='country_time'").itertuples():
    group=m[m.stage.eq(r.stage)]
    a=(group[r.reference]-group.actual).abs()
    b=(group.M-group.actual).abs()
    diffs=(a-b).groupby(group.code).mean()
    assert len(group)==r.rows and len(diffs)==r.systems and (diffs>0).sum()==r.wins
    assert abs(diffs.mean()-r.gain)<1e-8
s=D/'simulation'
df=pd.read_csv(s/'annual.csv.gz')
c=pd.read_csv(s/'central.csv')
check=df[df.year>=25].groupby(['level','pulse','mode','outcome'])[['treated','control','gap']].mean()
for q in c.itertuples():
    v=check.loc[q.level,q.pulse,q.mode,q.outcome]
    assert np.allclose([v.treated-v.control,v.gap-q.G4,q.treated_growth-q.untreated_growth],[q.late,q.A,q.A],atol=2e-7)
d=pd.read_csv(s/'all_settings.csv.gz').query("outcome=='enrolment' and mode=='full'")
assert len(d)==324
passed=(d.G4>2*d.G4_mcse)&(d.treated_growth>2*d.treated_growth_mcse)&(d.A>1+2*d.A_mcse)&(d.vs_none_A>1+2*d.vs_none_A_mcse)
assert passed.eq(d.pass1).all()
print(f'{len(expected)} first episodes across rules, {len(m)} country forecasts, {len(c)} reference contrasts, {len(d)} simulation tests checked.')
