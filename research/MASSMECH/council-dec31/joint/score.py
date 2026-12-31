"""Compare forecasts on common support and report country-level loss differences."""
from pathlib import Path
import numpy as np
import pandas as pd
from scipy.stats import t
from scipy.stats import false_discovery_control

out=Path(__file__).resolve().parent
rows=[]
tests=[]
def holm(p):
    order = np.argsort(p)
    a = np.zeros(len(p))
    a[order] = np.minimum(1,np.maximum.accumulate(p[order]*np.arange(len(a),0,-1)))
    return a
for path in sorted(out.glob('*-predictions.csv.gz')):
    edition,stage = path.name.split('-')[:2]
    data = pd.read_csv(path)
    data['first'] = data[data.paused].groupby(['code','model']).year.rank().eq(1)
    data['first'] = data['first'].eq(True)
    for sample,part in [('all',data),('paused',data[data.paused]),('continued',data[data.continued]),('first',data[data['first']]),
                        ('early',data[data.paused&data.year.lt(2015)]),('late',data[data.paused&data.year.ge(2015)]),
                        ('clean',data[data.paused&data.clean]),('low',data[data.paused&data.net.lt(80)]),
                        ('high',data[data.paused&data.net.ge(80)])]:
        if part.empty:
            continue
        for measure,actual,expected in [('net','net_change','net_pred'),('gross','gross_change','gross_pred'),
                                        ('roll','roll_up','roll_prob'),('any','net_up','net_prob'),('both','both','both_prob')]:
            g = part.assign(error=part[actual]-part[expected])
            g['loss'] = g.error**2
            values = g.groupby(['model','code'])[[actual,expected,'error','loss']].mean()
            for model,d in values.groupby(level=0):
                avg = d.mean()
                n = len(d)
                half = t.ppf(.975,n-1)*d.error.std()/np.sqrt(n)
                rows.append(dict(edition=edition,stage=stage,sample=sample,measure=measure,model=model,systems=n,
                                 periods=len(g[g.model==model]),actual=avg[actual],forecast=avg[expected],error=avg.error,
                                 lo=avg.error-half,hi=avg.error+half,loss=avg.loss))
            loss = values.loss.unstack('model')
            for model,ref in [('pause','long'),('long','level'),('annual_block','annual_iid'),('annual_persistent','annual_iid'),
                              ('annual_separate','annual_iid'),('annual_long','annual_iid'),('annual_ols','annual_iid'),
                              ('annual_iid','level'),('level','mean'),('level','flat')]:
                diff = loss[ref]-loss[model]
                if len(diff)<8 or not diff.std():
                    continue
                se = diff.std()/np.sqrt(len(diff))
                half = t.ppf(.975,len(diff)-1)*se
                tests.append(dict(edition=edition,stage=stage,sample=sample,measure=measure,model=model,benchmark=ref,
                                  systems=len(diff),periods=len(g[g.model==model]),improvement=100*diff.mean()/loss[ref].mean(),
                                  mean_gain=diff.mean(),lo=diff.mean()-half,hi=diff.mean()+half,
                                  p=2*t.sf(abs(diff.mean()/se),len(diff)-1),better=int((diff>0).sum())))
summary = pd.DataFrame(rows)
summary.to_csv(out/'models.csv',index=False)
result = pd.DataFrame(tests)
result['holm'] = holm(result.p.to_numpy())
result.to_csv(out/'comparisons.csv',index=False)
print(result.shape)
print(result.query("sample=='paused' and model=='pause' and measure in ['net','gross','roll']").round(2).to_string(index=False))
print(result[result.holm<.05].groupby(['sample','model','benchmark']).size().to_string())
