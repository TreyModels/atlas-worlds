"""Audit the existing national holdout and the available training histories."""
from pathlib import Path
import os
import numpy as np
import pandas as pd

root = Path(__file__).resolve().parent
repo = Path(os.environ.get('MASSMECH_ROOT',root.parent.parent))
panel = pd.read_csv(root/'panel.csv.gz').set_index(['code','year'])
pred = pd.read_csv(root/'transfer_predictions.csv.gz').set_index(['code','year'])
pauses = pd.read_csv(repo/'did-dec31/pause_windows.csv').rename(columns={'t':'year'})
pauses = pauses[pauses.treated].set_index(['code','year','stage'])
stages = ['primary','lower','upper','tertiary']
methods = ['flat','drift','ridge','network','blend','components']
pred['blend'] = .5*pred.network+.25*pred.flat+.25*pred.ridge
errors = []
for stage in stages:
    def outcome(key):
        return pred[pred.outcome.eq(stage+'_'+key)]
    roll = outcome('pupils').copy()
    age = outcome('age')
    gross = outcome('gross')
    base = panel[stage+'_gross'].reindex(gross.index)
    assert (base+gross.network).gt(0).all()
    roll['components'] = age.network + 100*np.log1p(gross.network/base)
    print(stage,'missing components',roll.components.isna().sum())
    roll = roll.dropna(subset=['components'])
    assert np.allclose(roll.actual,(age.actual+100*np.log1p(gross.actual/base)).reindex(roll.index),atol=1e-5)
    roll['pause'] = roll.index.isin(pauses.xs(stage,level='stage').index)
    for group,rows in [('all',roll),('pause',roll[roll.pause])]:
        mae = rows[methods].sub(rows.actual,axis=0).abs().groupby('code').mean()
        errors.append(dict(stage=stage,group=group,windows=len(rows),countries=len(mae),**mae.mean()))
result = pd.DataFrame(errors)
result.to_csv(root/'council_errors.csv',index=False,float_format='%.8g')
print(result.round(3).to_string(index=False))

mae = pred[['network','flat','blend']].sub(pred.actual,axis=0).abs().groupby([pred.outcome,'code']).mean()
mae = mae.groupby('outcome').mean()
print('Blend wins',sum(mae.blend<mae.network),'of',len(mae))
print(mae.div(mae.flat,axis=0).mean())

history = pd.read_csv(repo/'sustained-expansion/history/series.csv.gz')
history = history.query("code!='USA' and year<1998 and roll>0")
for stage,rows in history.groupby('stage'):
    pairs = rows.merge(rows.assign(year=rows.year+3),on=['code','year'],validate='one_to_one')
    print(stage,len(pairs),pairs.code.nunique())
wealth = pd.read_csv(repo/'did-review/wealth_input.csv.gz')
rounds = wealth.groupby(['code','year','program']).q.nunique()
complete = rounds[rounds.eq(5)]
print('Complete survey rounds',len(complete),'countries with at least three',sum(complete.groupby('code').size()>=3))
attendance = pd.read_csv(repo/'council-dec31/age-attendance/source.csv.gz')
attendance = attendance.query("code!='USA' and year>=1998 and year<=2024")
for stage in [1,2,3]:
    values = attendance[attendance.item.isin([f'NERT.{stage}.F.CP',f'NERT.{stage}.M.CP'])]
    pairs = values.pivot(index=['code','year'],columns='item',values='value').dropna().reset_index()
    pairs = pairs.merge(pairs.assign(year=pairs.year+3),on=['code','year'],validate='one_to_one')
    print('Participation gap',stage,len(pairs),pairs.code.nunique())
