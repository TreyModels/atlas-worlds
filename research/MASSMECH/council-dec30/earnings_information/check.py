"""Second calculation from a separate reading of the four contrasts and two follow-ups."""
from pathlib import Path
from hashlib import sha256
import csv, os
for name in ['OPENBLAS_NUM_THREADS','MKL_NUM_THREADS','OMP_NUM_THREADS','VECLIB_MAXIMUM_THREADS']:
    os.environ[name]='1'
import numpy as np
from scipy.stats import norm
from itertools import combinations
def closed_bonferroni(p):
    # Each adjusted value is the largest Bonferroni p of any subset containing the test.
    result=np.zeros(len(p))
    for size in range(1,len(p)+1):
        for subset in combinations(range(len(p)),size):
            idx=list(subset)
            result[idx]=np.maximum(result[idx],min(1,size*p[idx].min()))
    return result
root=Path(__file__).resolve().parent
assert sha256((root/'PLAN.md').read_bytes()).hexdigest()=='52c73fc0325190a4465da73588c7840d328c5ee9771364ba6ad109a41eb8f6f5'
x=np.array([366,.042,-.149,7.796,.020,.18])
se=np.array([29,.025,.081,4.93,.024,.098])
dx=.5*np.array([1,.001,-.001,.001,.001,.01])
ds=.5*np.array([1,.001,.001,.01,.001,.001])
rows=list(csv.DictReader((root/'results.csv').open()))
assert len(rows)==18
for scenario,shift in [('printed',0),('cautious',-1),('favorable',1)]:
    part=[row for row in rows if row['case']==scenario]
    assert [row['id'] for row in part]==['DR_premium','DR_return','MG_gap','MG_attend','DR_complete','DR_years']
    b=x+shift*dx
    s=se-shift*ds
    lo,hi=norm.interval(.95,loc=b,scale=s)
    p=2*norm.sf(abs(b/s))
    adj=closed_bonferroni(p[:4])
    rej=adj<=.05
    for key,v in [('estimate',b),('se',s),('p2',p),('lo95',lo),('hi95',hi),('holm_p',adj),('holm_reject',rej)]:
        recorded=[float(row[key]) for row in part[:len(v)]]
        np.testing.assert_allclose(recorded,v,atol=0,rtol=1e-11)
    assert all(r['holm_p']==r['holm_reject']=='' for r in part[4:])
    print(scenario,'verified. Family decisions',rej,'Joint passes',np.sum(rej.reshape(2,2).all(1)))
