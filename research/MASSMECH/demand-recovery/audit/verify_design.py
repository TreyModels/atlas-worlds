"""Reconstruct all annual observation flags independently from the archived aggregate inputs."""
from pathlib import Path
import sys
import hashlib
import numpy as np
import pandas as pd

here=Path(__file__).resolve().parent
p=here.parent/'pilot'
r=Path(sys.argv[1]) if len(sys.argv)>1 else here.parents[1]
for row in (p/'SOURCES.sha256').read_text().splitlines():
    h,name=row.split('  ',1)
    if hashlib.sha256((r/name).read_bytes()).hexdigest()!=h:
        raise ValueError(name)
a=pd.read_csv(r/'motor-test/aggregate.csv.gz',low_memory=False,dtype={'stage':str})
g=pd.read_csv(r/'persistence-hysteresis/government/spending.csv')
w=pd.read_csv(r/'persistence-hysteresis/premiums.csv')
m=pd.read_csv(p/'design.csv').set_index(['code','year']).sort_index()
yrs=list(range(1998,2025))
inc=a[a.stage=='1'].pivot(index='code',columns='year',values='income').reindex(columns=yrs)
inc=inc.loc[(inc>0).all(axis=1)]
expected=np.log(inc).diff(axis=1).iloc[:,1:]
pd.testing.assert_index_equal(expected.stack().index,m.index)
np.testing.assert_allclose(m.dlog_ppp_pc,expected.stack(),atol=1e-12,rtol=1e-10)
assert len(inc)==187 and len(m)==4862 and len(m.columns)==14
regions=a[['code','region']].drop_duplicates().set_index('code').region
assert m.region.tolist()==[regions[c] for c,y in m.index]
print('Matched all log income changes and regions.')
rows=[]
for stage,level in [('primary','1'),('secondary','3'),('tertiary','5T8')]:
    a1=a[a.stage==level].set_index(['code','year'])
    g1=g[g.stage==stage].set_index(['code','year'])
    w1=w[w.definition=='monthly_'+stage].set_index(['code','year'])
    assert a1.index.is_unique and w1.index.is_unique and g1.index.is_unique
    E=set(a1[(a1['roll']>0)&(a1.age>0)].index)
    P=set(a1.dropna(subset=['private','public']).index)
    G=set(g1[(g1.real_total>0)&(g1.population>0)].index)
    W={i:(v.source,v.notes if isinstance(v.notes,str) else '') for i,v in
       w1.dropna(subset=['premium','source']).iterrows()}
    for field,available in [('E',E),('P',P),('G',G),('W',W)]:
        flags=[int((c,y) in available and (c,y-1) in available and
                  (field!='W' or W[c,y-1]==W[c,y])) for c,y in m.index]
        np.testing.assert_array_equal(flags,m[f'{stage}_{field}'])
    for start,period in [(1999,'initial'),(2012,'later')]:
        y=m.index.get_level_values('year')
        use=m.loc[(y>=start)&(y<start+13),[f'{stage}_{x}' for x in 'EPGW']]
        freq=use.all(axis=1)
        rows.append(dict(stage=stage,period=period,total=len(use),complete=int(freq.sum()),
                     systems_with_complete=int(freq.groupby('code').any().sum()),
                     systems_with_pay=int(use[stage+'_W'].groupby('code').any().sum()),
                     systems_with_public_spend=int(use[stage+'_G'].groupby('code').any().sum())))
v=pd.DataFrame(rows)
u=pd.read_csv(p/'coverage.csv')
np.testing.assert_array_equal(u.set_index(['stage','period']).all_five.sort_index(),
                              v.set_index(['stage','period']).complete.sort_index())
print('Matched all 58,344 reporting flags. Complete means all five indicators change observably.')
print(v.to_string(index=False))
v.to_csv(here/'observation_counts.csv',index=False)
