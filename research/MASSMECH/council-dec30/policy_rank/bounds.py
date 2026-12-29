"""Sharp bounds for counts from seven published margins and a score histogram."""
import csv
import itertools
import os
import warnings

for lib in ['OMP','OPENBLAS','MKL','VECLIB','NUMEXPR']:
    os.environ[lib+'_NUM_THREADS']='1'
import numpy as np
from scipy.optimize import milp, LinearConstraint

def save(name, fields, rows):
    with open(name+'.csv','w',newline='') as f:
        out=csv.writer(f,lineterminator='\n')
        out.writerow(fields)
        out.writerows(rows)

def intersection(ns):
    return max(0,sum(ns)-(len(ns)-1)*N),min(ns)

N=37
with open('margins.csv',newline='') as f:
    r=list(csv.DictReader(f))
assert len(r)==7 and r[0]['topic']=='rank'
M=np.array([[int(v[k]) for k in ('no','partly','yes')] for v in r],dtype=int)
assert (M>=0).all()
complete=M.sum(axis=1)==N
if not complete[0]:
    raise ValueError('Rank row incomplete')
defs={'yes':2,'partly_or_yes':1}
pairs=[]
for name,k in defs.items():
    found=int(M[0,k:].sum())
    for v,counts,ok in zip(r[1:],M[1:],complete[1:]):
        if ok:
            other=int(sum(counts[1:]))
            pairs.append([name,found,v['topic'],other,*intersection([found,other])])
save('pairwise',['rank_rule','rank_n','other','other_any_n','both_min','both_max'],pairs)
if not complete.all():
    raise ValueError('Only pair bounds available')
def row(rule,method,count,a,b):
    return [rule,method,count,a,b,count-b,count-a]
fields=['rank_rule','evidence','rank_n','rank_only_min','rank_only_max','also_other_min','also_other_max']
rows=[]
for name,k in defs.items():
    found=int(M[0,k:].sum())
    rows.append(row(name,'margins',found,*intersection([found]+list(M[1:,0]))))
save('results',fields,rows)
with open('scores.csv',newline='') as f:
    scores=list(csv.DictReader(f))
assert [int(x['score']) for x in scores]==list(range(15))
freq=np.array([int(x['systems']) for x in scores],dtype=int)
points=int(M[:,2].sum()*2+M[:,1].sum())
by_score=int(freq@np.arange(15))
print('Count, points by margins and by index',freq.sum(),points,by_score)
if (freq<0).any() or freq.sum()!=N or points!=by_score:
    raise ValueError('Incompatible index. Margins only.')

# A variable is the number of systems with a given anonymous pattern.
# No jurisdiction identifiers, microdata, simulated people or assignments to systems.
patterns=np.array(list(itertools.product(range(3),repeat=7)),dtype=int)
totals=patterns.sum(axis=1)
mat=np.array([patterns[:,i]==j for i in range(7) for j in range(3)]
             +[totals==h for h in range(15)],dtype=int)
target=np.r_[M.ravel(),freq]
def extreme(objective,direction):
    with warnings.catch_warnings():
        warnings.filterwarnings('ignore',message='Unrecognized options detected.*',category=RuntimeWarning)
        fit=milp(direction*objective,integrality=1,
                 constraints=LinearConstraint(mat,target,target),
                 options={'time_limit':30,'threads':1,'mip_rel_gap':0})
    if not fit.success:
        raise RuntimeError('Joint audit stopped. Margins only. '+fit.message)
    counts=np.rint(fit.x).astype(int)
    assert np.max(np.abs(counts-fit.x))<1e-6
    assert (counts>=0).all() and np.array_equal(mat@counts,target)
    best=int(counts@objective)
    assert abs(fit.fun-best*direction)<1e-6
    return best
for name,k in defs.items():
    found=int(M[0,k:].sum())
    test=((patterns[:,0]>=k)&(patterns[:,1:].sum(axis=1)==0)).astype(int)
    low,high=[extreme(test,direction) for direction in (1,-1)]
    rows.append(row(name,'margins_and_scores',found,low,high))
save('results',fields,rows)
