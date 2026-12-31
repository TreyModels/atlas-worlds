import pandas as pd,numpy as np
from pathlib import Path
base=Path(__file__).resolve().parent
x=pd.read_csv('policy.csv')
assert len(x.query("policy=='joint'"))==26 and len(x.query("policy=='free_only'"))==20 and len(x.query("policy=='comp_only'"))==22
assert not x.duplicated(['code','year']).any()
for n in ['estimates','cross','extensions','primary','focused','pauses','persistence']:
    d=pd.read_csv(n+'.csv')
    print(n,len(d),d.effect.notna().sum(),d.effect_lo.notna().sum())
    assert np.allclose(d.effect,d.treated_change-d.control_change)
    assert not d.duplicated(['stage','study','detail','variant','outcome']).any()
    if n=='primary':
        q=d.pivot(index='detail',columns='outcome',values='effect')
        assert np.allclose(q.rate,q.repeat_rate+q.other_rate)
for name,table in [('comparisons','estimates'),('cross_pairs','cross'),('extra_pairs','extensions')]:
    groups=['study','stage','outcome','detail','variant']
    rows=[]
    for g in pd.read_csv(name+'.csv.gz',chunksize=100000):
        if 'weighted' not in g:
            g['weighted']=g.effect*g.weight
            g['placebo_w']=g.placebo*g.weight
        rows.append(g.groupby(groups+['case','year'])[['weight','weighted','placebo_w']].sum())
    a=pd.concat(rows).groupby(level=list(range(7))).sum().reset_index()
    a['effect']=a.weighted/a.weight
    a['placebo']=a.placebo_w/a.weight
    if 'weighted' not in g: a.drop(columns=['weighted','placebo_w']).to_csv(name+'_by_case.csv',index=False)
    b=a.groupby(groups)[['weight','weighted','placebo_w']].sum()
    d=pd.read_csv(table+'.csv').set_index(groups).loc[b.index]
    assert np.allclose(b.weight,1)
    assert np.allclose(b.weighted,d.effect)
    assert np.allclose(b.placebo_w,d.placebo)
    print(name,len(a),'verified')
