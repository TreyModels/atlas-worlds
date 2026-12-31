"""Inspect calendar and data support, the effects of unusual changes, and forecast calibration."""
import pandas as pd
from pathlib import Path
import numpy as np
out = Path(__file__).resolve().parent
d = pd.read_csv(out/'panel.csv.gz')
rows = []
groups = []
for file in sorted(out.glob('*-predictions.csv.gz')):
    edition,stage = file.name.split('-')[:2]
    a = pd.read_csv(file)
    source = d[(d.edition==edition)&(d.stage==stage)].copy()
    source['delta'] = np.log(source.roll/source.groupby('code').roll.shift())
    source['jump'] = source.delta.abs().gt(np.log(1.25))
    g = source.set_index(['code','year'])
    p = a[a.model.eq('annual_iid')].copy()
    for j in range(1,4):
        p['jump'+str(j)] = g.jump.reindex(pd.MultiIndex.from_arrays([p.code,p.year+j])).values
    p['jump'] = p[['jump1','jump2','jump3']].any(axis=1)
    for name,x in [('all',p),('paused',p[p.paused]),('no_jump',p[p.paused&~p.jump]),('jump',p[p.paused&p.jump]),
                   ('low',p[p.paused&p.net.lt(80)]),('high',p[p.paused&p.net.ge(80)])]:
        v = x.groupby('code')[['gross_change','gross_pred','net_change','net_pred','roll_up','roll_prob','both','both_prob']].mean()
        rows.append(dict(edition=edition,stage=stage,sample=name,systems=len(v),windows=len(x),**v.mean().to_dict()))
    z = a[a.model.isin(['annual_iid','annual_block','annual_separate','pause','long'])].copy()
    z['sector'] = z.code.map(source.drop_duplicates('code').set_index('code').region)
    z['net_group'] = np.where(z.net<80,'low','high')
    z['region'] = z.sector.fillna('other')
    for label in ['region','net_group']:
        for (model,sector),q in z.groupby(['model',label]):
            v = q.groupby('code')[['net_change','net_pred','gross_change','gross_pred','roll_up','roll_prob','both','both_prob']].mean()
            groups.append(dict(edition=edition,stage=stage,model=model,group=label,sector=sector,systems=len(v),windows=len(q),**v.mean().to_dict()))
pd.DataFrame(rows).to_csv(out/'sensitivity.csv',index=False)
pd.DataFrame(groups).to_csv(out/'calibration-groups.csv',index=False)
print(pd.DataFrame(rows).query("stage=='upper'").round(2).to_string(index=False))
# Match the full sample of paused dates to the conditional forecasts.
histories = pd.read_csv(out.parent/'age-attendance/histories.csv.gz').query("stage=='upper' and pause==1 and main")
pred = pd.read_csv(out/'feb-upper-predictions.csv.gz').query("model=='annual_iid' and paused")
v = histories.merge(pred[['code','year']],left_on=['code','t'],right_on=['code','year'],how='left',indicator=True)
v['forecast'] = v._merge.eq('both')
v['early'] = v.t.lt(2010)
v['sample'] = np.select([v.forecast,v.early],['forecast','early'],default='other')
print(v.groupby('sample')[['after_net','after_gross','after_roll_change']].agg(['size','mean']).round(2))
v[['code','t','sample','net0','after_net','after_gross','after_roll_change']].to_csv(out/'excluded.csv',index=False)
