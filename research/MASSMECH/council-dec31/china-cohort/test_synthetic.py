"""Self-contained synthetic checks. No real files are discovered or loaded."""
from pathlib import Path
import tempfile
import json
import numpy as np
import pandas as pd
import transition as study

def make():
    rng = np.random.default_rng(22)
    n = 3600
    pid = np.arange(1, n+1)
    family = 10000 + (pid - 1)//2
    years = 13 + (pid % 3)
    sex = rng.integers(0, 2, n)
    t = {}
    t[2020,'person'] = pd.DataFrame(dict(pid=pid, age=years, gender=sex,
        cfps2020sch=3, qc1=1, qs5=-8, urban20=rng.integers(0,2,n),
        rswt_natcs20n=rng.uniform(.5, 2, n), kr425=rng.integers(1,6,n),
        psu=1+(pid%40), subpopulation=1+pid%4))
    t[2020,'childproxy'] = pd.DataFrame(dict(pid=pid, age=years, gender=sex,
        cfps2020sch=3, wc1=1, wt1=1, wt2=rng.integers(0,2,n), wt3=0, wt8=0))
    t[2020,'famconf'] = pd.DataFrame(dict(pid=pid, fid20=family))
    f = np.unique(family)
    t[2020,'famecon'] = pd.DataFrame(dict(fid20=f, fincome1=rng.uniform(2000, 99999, len(f)),familysize20=4))
    category = rng.choice([0,1,2,3,4,5,6],size=n,p=[.1,.18,.28,.22,.07,.05,.1])
    t[2022,'person'] = pd.DataFrame(dict(pid=pid, age=years+2, gender=sex,
        cfps2022sch=np.choose(category,[3,3,4,4,4,5,3]), qc1=np.where(category==0,0,1),
        qs5=np.choose(category,[-8,-8,1,3,2,-8,-8]))).loc[category!=6]
    t[2022,'childproxy'] = pd.DataFrame(dict(pid=pid[category==1], age=(years+2)[category==1],
        gender=sex[category==1], cfps2022sch=3, wc1=1))
    return t

def checks():
    tables=make()
    x=study.classify(tables)
    assert x.index.is_unique and len(x)==3600
    assert x.destination.eq('unlinked').sum()>30
    assert x.destination.eq('vocational_high').sum()>30
    assert x.advanced.notna().sum()==x.observed.sum()
    assert x.advanced.isna().sum()==(~x.linked).sum()
    result=study.make_report(tables)
    assert result['outcomes']['advanced']['rate']>0.5
    assert result['contrasts']['higher_income']['advanced'] is not None
    assert result['outcomes']['linked']['rate']<1
    assert result['contrasts']['academic_tutoring']['advanced'] is not None
    assert result['baseline_n_rounded']==3600
    assert result['age_standardized']['higher_income']['advanced'] is not None
    # Proxy information remains usable when the person response is missing.
    tables[2020,'person'].loc[0,'qc1']=-8
    tables[2020,'childproxy'].loc[0,'wt2']=1
    assert study.classify(tables).loc[1,'academic_tutoring']==1
    tables[2020,'childproxy'].loc[1,['wt2','wt3','wt8']]=[0,-8,-8]
    assert pd.isna(study.classify(tables).loc[2,'academic_tutoring'])
    tables[2020,'childproxy'].loc[2,['wt1','wt2','wt3','wt8']]=[0,-8,-8,-8]
    assert study.classify(tables).loc[3,'academic_tutoring']==0
    # Duplicate conflicting keys fail rather than multiplying observations.
    bad=make()
    bad[2020,'famconf'] = pd.concat([bad[2020,'famconf'],pd.DataFrame({'pid':[1],'fid20':[9]})])
    try:
        study.classify(bad)
    except ValueError:
        pass
    else:
        raise AssertionError('Duplicate key not rejected')
    sparse=make()
    sparse[2022,'person']['qs5']=1
    assert study.make_report(sparse)['outcomes']['vocational'] is None
    assert study.estimate(pd.DataFrame({'weight':[1.]*59,'y':[0]*29+[1]*30}),'y') is None
    # Exercise Stata loading with only temporary self-generated data.
    with tempfile.TemporaryDirectory(prefix='cfps-synthetic-') as temp:
        root=Path(temp)
        for (year,part),frame in tables.items():
            frame.to_stata(root/f'cfps{year}{part}_synthetic.dta',write_index=False,version=118)
        reloaded=study.load(root)
        report=study.make_report(reloaded)
        assert report==study.make_report(tables)
        assert 'pid' not in json.dumps(report)
    print('Synthetic tests passed.')
if __name__=='__main__':
    checks()
