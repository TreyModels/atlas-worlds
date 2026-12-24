"""Post-discovery sensitivity: exclude suspect early Cambodia lower-age values."""
import hashlib,json,math
from pathlib import Path
import numpy as np
HERE=Path(__file__).resolve().parent
src=HERE/'results.json'
x=json.loads(src.read_text())
if x['status']!='complete_exploratory':raise ValueError('original run incomplete')
obs={(r['indicator'],r['year']):r['value_pct'] for r in x['observed_cells']}
bank={}
for r in x['runs']:
    bank.setdefault(r['config'],{})[r['seed']]={(i['indicator'],i['year']):i['value_pct'] for i in r['series']}
avg={c:{k:float(np.mean([d[10001][k],d[10002][k]])) for k in d[10001]} for c,d in bank.items()}
test=[tuple(k) for k in x['testkeys']]
def loss(pred,target,keys):
    values=[]
    for i in ('NERT.1.CP','NERT.2.CP'):
        values.append(np.mean([(pred[k]-target[k])**2 for k in keys if k[0]==i]))
    return float(math.sqrt(np.mean(values)))
specs={'original':[tuple(k) for k in x['trainkeys']],
       'exclude_early_lower':[('NERT.1.CP',2000),('NERT.1.CP',2010),('NERT.2.CP',2010)],
       '2010_only':[('NERT.1.CP',2010),('NERT.2.CP',2010)]}
rows=[]
for name,keys in specs.items():
    vals={c:loss(p,obs,keys) for c,p in avg.items()}
    best=min(vals,key=lambda c:(vals[c],c))
    rec=[]
    for c in avg:
        truth=bank[c][20001]
        chosen=min(avg,key=lambda k:(loss(avg[k],truth,keys),k))
        rec.append({'truth':c,'selected':chosen,'exact':c==chosen})
    rows.append({'specification':name,'keys':keys,'selected':best,'training_rmse_pp':vals[best],
                 'test_rmse_pp':loss(avg[best],obs,test),'exact_recovery':sum(r['exact'] for r in rec),
                 'n_truths':len(rec),'cases':rec})
out={'status':'posthoc_sensitivity_not_validation','reason':'2005 independent survey calls early NERT.2 values into question',
     'input_sha256':hashlib.sha256(src.read_bytes()).hexdigest(),'results':rows}
(HERE/'sensitivity.json').write_text(json.dumps(out,indent=2)+'\n')
print(json.dumps(rows,indent=2))
