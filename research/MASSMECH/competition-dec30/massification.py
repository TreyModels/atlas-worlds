"""Exploratory retrospective test. Gross ratios, not individual investment."""
from pathlib import Path
import numpy as np
import pandas as pd
from scipy.special import expit, logit
root = Path.home()/'code/atlas-wt-mass-schooling-figures/research/MASSMECH'
data = pd.read_csv(root/'trajectories/results/transition_cases.csv')
stages = ['primary','lower','upper','tertiary']
ratio = data.pivot(index=['code','year'],columns='stage',values='ratio')
rng = np.random.default_rng(20261230)
results = []
for stage, adjacent in zip(stages, stages[1:]+['tertiary']):
    cases = data[data.stage==stage].copy()
    cases['pressure'] = ratio[adjacent].reindex(pd.MultiIndex.from_frame(cases[['code','year']])).values
    cases = cases.dropna(subset=['pressure'])
    # Fixed, pre-score rule: 0.2 log odds per three years at 50%
    # exposure. Compare equal constant growth and no change.
    p = cases.ratio.clip(0.01,99.99)/100
    exposure = cases.pressure.clip(0,100)/100
    cases['floor'] = 100*(expit(logit(p)+0.4*exposure)-p)
    cases['constant'] = 100*(expit(logit(p)+0.2)-p)
    cases['zero'] = 0
    cases['trend'] = cases.previous
    for subset, sample in [('all',cases),('below90',cases[cases.ratio<90])]:
        errors = sample[['floor','constant','zero','trend']].sub(sample.change,axis=0).abs()
        means = errors.mean()
        diff = (errors.floor-errors.constant).groupby(sample.code).agg(['sum','size'])
        draw = rng.integers(0,len(diff),size=(20000,len(diff)))
        boot = diff['sum'].to_numpy()[draw].sum(axis=1)/diff['size'].to_numpy()[draw].sum(axis=1)
        results.append(dict(stage=stage,sample=subset,n=len(sample),systems=len(diff),
           up=(sample.change>=3).mean(),down=(sample.change<=-3).mean(),
           pupil_growth=(sample.droll>0).mean(),**means.to_dict(),
           lo=np.quantile(boot,.025),hi=np.quantile(boot,.975)))
print(pd.DataFrame(results).round(3).to_string(index=False))
pd.DataFrame(results).to_csv('massification.csv',index=False)
print(data.groupby('stage').agg(n=('change','size'),up=('change',lambda s:(s>=3).mean()),down=('change',lambda s:(s<=-3).mean()),pupils=('droll',lambda s:(s>0).mean())))
