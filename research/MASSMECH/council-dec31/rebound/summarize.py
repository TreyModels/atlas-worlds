"""Summarize simulated sampling distributions without interpreting them as causal tests."""
import pandas as pd
import numpy as np
from pathlib import Path
root = Path(__file__).resolve().parent
rows, pairs = [], []
for file in sorted(root.glob('*-draws.csv.gz')):
    stage,cut = file.name.split('-')[:2]
    data = pd.read_csv(file)
    actual = pd.read_csv(root/f'{stage}-{cut}-observed.csv').set_index('sample')
    measures = actual.columns
    for (model,sample),g in data.groupby(['model','sample']):
        use = g[g.systems.ge(10)&g.controls.ge(10)]
        for name in measures:
            x = use[name]
            obs = actual.loc[sample,name]
            tail = (x>=obs).mean()
            rows.append(dict(stage=stage,cut=cut,model=model,sample=sample,measure=name,n=len(x),observed=obs,
                             mean=x.mean(),sd=x.std(),mcse=x.sem(),lo=x.quantile(.025),hi=x.quantile(.975),
                             at_least=tail,mcse_tail=np.sqrt(tail*(1-tail)/len(x)) if len(x) else np.nan))
    for name in ['estimated','level_noise']:
        a = data[data.model.eq(name)].set_index(['sample','replication'])
        b = data[data.model.eq(name+'_separate')].set_index(['sample','replication'])
        assert a[['n','systems']].equals(b[['n','systems']])
        diff = a[measures]-b[measures]
        for sample,g in diff.groupby(level=0):
            for measure in ['positive','positive_gap','later','later_gap']:
                x = g[measure]
                pairs.append(dict(stage=stage,cut=cut,model=name,sample=sample,measure=measure,mean=x.mean(),mcse=x.sem(),
                                  lo=x.quantile(.025),hi=x.quantile(.975)))
pd.DataFrame(rows).to_csv(root/'summary.csv',index=False)
pd.DataFrame(pairs).to_csv(root/'paired.csv',index=False)
print(pd.DataFrame(rows).query("stage=='upper' and sample=='main' and measure=='positive'").round(3).to_string(index=False))
