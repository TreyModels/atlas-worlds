"""National trajectories of enrolment at any level among upper-secondary-age girls.

Source is UIS total NER (NERT.3), not level-specific upper-secondary NER.
"""
from pathlib import Path
import json, hashlib
import numpy as np
import pandas as pd

OUT=Path(__file__).resolve().parent
L=Path.home()/'overnight-research-local'
D=Path.home()/'atlas-work-2026-11-23/lead_verify/mirror/data/data'
path=next((L/'historical/expanded_matrix/education/extract/upper_secondary_net_enrolment').glob('*.csv'))
meta=json.loads((D/'meta.json').read_text())
countries={k:v['region'].strip() for k,v in meta.items() if v['region'].strip()!='Aggregates'}
s=pd.read_csv(path).rename(columns={'Code':'code','Year':'year','Girls':'girls','Boys':'boys'})
s=s[s.code.isin(countries)].dropna(subset=['girls'])
s=s[['code','year','girls','boys']]
assert not s.duplicated(['code','year']).any()
base=s[s.year.isin([1995,2000,2005,2010]) & s.girls.between(30,70,inclusive='left')].copy()
after=s.rename(columns={'year':'endyear','girls':'girls_end','boys':'boys_end'});after['year']=after.endyear-10
a=base.merge(after,on=['code','year'],validate='one_to_one').sort_values(['code','year'])
a=a.drop_duplicates('code',keep='first').copy()
a['girls_gain']=a.girls_end-a.girls
a['boys_gain']=a.boys_end-a.boys
a['region']=a.code.map(countries)
a['trajectory']=np.select([a.girls_gain>=15,a.girls_gain<5],['fast +15pp','slow <5pp'],default='intermediate 5–15pp')
features=['fertility','u5mr','electricity','wage_emp','emp_agri','urban','flfp','gdppc_log']
for c in features:
    p=D/(c+'.json')
    x=pd.DataFrame(json.loads(p.read_text()),columns=['code','year',c]).drop_duplicates(['code','year'])
    if c=='gdppc_log': x[c]=np.log(x[c].where(x[c]>0))
    for offset,label in [(-10,'before'),(0,'base'),(10,'after'),(20,'later')]:
        y=x.rename(columns={c:c+'_'+label}).copy(); y.year-=offset
        a=a.merge(y,on=['code','year'],how='left',validate='one_to_one')
    a[c+'_prechange']=a[c+'_base']-a[c+'_before']
    a[c+'_postchange']=a[c+'_after']-a[c+'_base']
    a[c+'_laterchange']=a[c+'_later']-a[c+'_after']
# Female tertiary gross is a ratio across different ages and can exceed 100%.
ter=next((L/'historical/expanded_matrix/education/extract/tertiary_gross_enrolment').glob('*.csv'))
t=pd.read_csv(ter).rename(columns={'Code':'code','Year':'year','Girls':'ter_gross_female'})[['code','year','ter_gross_female']]
t=t[t.code.isin(countries)]
for offset,label in [(0,'base'),(10,'after'),(20,'later')]:
    y=t.rename(columns={'ter_gross_female':'ter_'+label}).copy();y.year-=offset
    a=a.merge(y,on=['code','year'],how='left',validate='one_to_one')
a['ter_during']=a.ter_after-a.ter_base
a['ter_later']=a.ter_later-a.ter_after
a.to_csv(OUT/'country_windows.csv',index=False)

comparisons=[]
for yr,g in a.groupby('year'):
    records=list(g.itertuples(index=False))
    for i,x in enumerate(records):
        for y in records[i+1:]:
            if abs(x.girls-y.girls)>3: continue
            if abs(x.girls_gain-y.girls_gain)<15: continue
            hi,lo=(x,y) if x.girls_gain>y.girls_gain else (y,x)
            row={'origin':int(yr),'fast_code':hi.code,'slow_code':lo.code,'fast_region':hi.region,'slow_region':lo.region,'fast_base':hi.girls,'slow_base':lo.girls,'fast_gain':hi.girls_gain,'slow_gain':lo.girls_gain,'gain_diff':hi.girls_gain-lo.girls_gain}
            for c in features:
                for suffix in ['base','prechange','postchange']:
                    row[f'fast_{c}_{suffix}']=getattr(hi,f'{c}_{suffix}')
                    row[f'slow_{c}_{suffix}']=getattr(lo,f'{c}_{suffix}')
            comparisons.append(row)
pairs=pd.DataFrame(comparisons).sort_values('gain_diff',ascending=False)
pairs.to_csv(OUT/'divergent_pairs.csv',index=False)
summaries=[]
for var in features:
 for period in ['base','prechange','postchange','laterchange']:
    v=f'{var}_{period}'; z=a.dropna(subset=[v]); q={'variable':v,'n':len(z)}
    for label in ['fast +15pp','slow <5pp','intermediate 5–15pp']:
        k=z[z.trajectory==label];q[label+'_n']=len(k);q[label+'_median']=float(k[v].median()) if len(k) else None
    summaries.append(q)
for v in ['ter_during','ter_later']:
 z=a.dropna(subset=[v]);q={'variable':v,'n':len(z)}
 for label in ['fast +15pp','slow <5pp','intermediate 5–15pp']:
    k=z[z.trajectory==label];q[label+'_n']=len(k);q[label+'_median']=float(k[v].median()) if len(k) else None
 summaries.append(q)
pd.DataFrame(summaries).to_csv(OUT/'indicator_summaries.csv',index=False)
out={'n_countries':int(a.code.nunique()),'origin_counts':a.year.value_counts().sort_index().to_dict(),
 'trajectory_counts':a.trajectory.value_counts().to_dict(),'regions':a.groupby(['region','trajectory']).size().to_dict(),
 'girls_gain_quantiles':a.girls_gain.quantile([.1,.25,.5,.75,.9]).to_dict(),
 'pairs':len(pairs),'pair_countries':len(set(pairs.fast_code)|set(pairs.slow_code)),
 'paired_sex_n':int(a.boys_gain.notna().sum()),'paired_sex_median_girls_gain':float(a.loc[a.boys_gain.notna(),'girls_gain'].median()),
 'paired_sex_median_boys_gain':float(a.boys_gain.median()),
 'source_sha256':hashlib.sha256(path.read_bytes()).hexdigest()}
out['regions']={f'{k[0]} | {k[1]}':int(v) for k,v in out['regions'].items()}
(OUT/'summary.json').write_text(json.dumps(out,indent=2)+'\n')
print(json.dumps(out,indent=2))
