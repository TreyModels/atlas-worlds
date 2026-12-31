"""Secondary checks after review.py. Keep both the original and sensitive specifications."""
import pandas as pd
from pathlib import Path
out=Path(__file__).resolve().parent
r=pd.read_csv(out/'release_checks.csv').query("main")
z=r.dropna(subset=['Nov_net_change','Nov_gross_change']).copy()
for i in [0,3]:
    for k in ['999977','999978']:
        z=z[z[f'Feb_{k}_{i}']==z[f'Nov_{k}_{i}']]
z.to_csv(out/'same_definition.csv',index=False)
print('same definition',len(z),z.code.nunique(),z.groupby('code')[['Feb_net_change','Nov_net_change','Feb_gross_change','Nov_gross_change']].mean().mean().to_dict())
print('same sign',((z.Feb_net_change>0)==(z.Nov_net_change>0)).sum())
print('out-of-school count fell',sum(r.Feb_outside_change<0),'rate rose',sum(r.Feb_net_change>0))
print('both more school and more outside',sum((r.Feb_net_change>0)&(r.Feb_outside_change>0)))
a=pd.read_csv(out/'ages.csv')
s=a.dropna(subset=['primary_after','lower_after','upper_after','primary_during','lower_during','upper_during'])
for name,g in [('initial',s),('within five',s[s.lower0.between(s.upper0-5,s.upper0+5)]),('six years',a[a.upper6.notna()])]:
    print(name,len(g),g.code.nunique(),g.groupby('code')[['primary0','lower0','upper0','primary_after','lower_after','upper_after','upper_later','upper_cumulative']].mean().mean().round(2).to_dict())
p=pd.read_csv(out/'survey_pairs.csv').query("dhs_mics and attendance0>0 and attendance1>0")
print('DHS/MICS sensitivity',len(p),p.code.nunique(),p.groupby('code')[['survey_gain','uis_gain','absolute_gap','same_sign']].mean().mean().round(2).to_dict())
meta=[]
for release in ['Feb','Nov']:
    f=pd.read_csv(out/f'{release}_metadata.csv.gz').query("item=='NERT.3.CP' and TYPE=='Source:Data sources'")
    for k in [0,3]:
        x=r[['code','t']].assign(year=r.t+k).merge(f[['code','year','METADATA']],on=['code','year'],how='left')
        assert not x.duplicated(['code','t']).any()
        meta.append(x.set_index(['code','t']).METADATA.rename(f'{release}_{k}'))
sources=pd.concat(meta,axis=1)
sources.to_csv(out/'source_changes.csv')
print('source changes',[(k,(sources[f'Feb_{k}']!=sources[f'Nov_{k}']).sum()) for k in [0,3]])
