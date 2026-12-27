"""Generate matched synthetic histories and score frozen predictions in held-out worlds."""
import os
for key in ('OPENBLAS_NUM_THREADS','OMP_NUM_THREADS','VECLIB_MAXIMUM_THREADS','MKL_NUM_THREADS'):
    os.environ[key]='1'
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
import sys
import warnings
import numpy as np
import pandas as pd

here=Path(__file__).resolve().parent
sys.path.insert(0,sys.argv[1])
import worlds
from eduengine.measure import completion_cohort

world_names=['low_pay','exam_race','excess_demand']
arms=['neither','state','household','both']
features=['primary_completion','lower_completion','upper_completion','lower_roll','upper_roll']
study=here.parents[1]/'overnight-research-2026-12-23'

def calendars():
    years=np.arange(1990,2020)
    cols=[]
    for stage in range(1,4):
        a=np.load(study/f'mass-schooling-figures/observed-audit/draws/CR.{stage}-chart.npz')
        cols.append(pd.DataFrame(a['reported'],index=a['codes'],columns=a['years']).reindex(columns=years))
    panel=pd.read_csv(study/'cross-level-dec26/annual_panel.csv.gz')
    for col in features[-2:]:
        cols.append(panel.pivot(index='code',columns='year',values=col).reindex(columns=years).notna())
    codes=sorted(set.union(*(set(d.index) for d in cols)))
    masks=np.stack([d.reindex(index=codes,fill_value=False).to_numpy(dtype=bool) for d in cols],axis=2)
    keep=(masks[:,:10].any(1)&masks[:,20:].any(1)).any(1)
    codes=np.array(codes)[keep];masks=masks[keep]
    order=np.random.default_rng(89123).permutation(len(codes))
    return [(codes[i],masks[i]) for i in order]

def simulate(task):
    world,seed,arm,code,mask=task
    engine=worlds.make(world,N=100,start_year=1960,T=65,measure_from=30,seed=seed)
    step=engine.step
    changes={'neither':[],'household':['kappa'],'state':['budget_per_child'],'both':['budget_per_child','kappa'],'outsider':['vac0']}[arm]
    initial={k:engine.p[k] for k in changes}
    def intervene(t):
        ramp=np.clip((1960+t-1999)/5,0,1)
        for k,v in initial.items():engine.p[k]=v*(1+.5*ramp)
        step(t)
    engine.step=intervene
    with warnings.catch_warnings(record=True) as warns:
        warnings.simplefilter('always')
        engine.run()
    values=[]
    for year in range(1990,2020):
        series=[100*completion_cohort(engine,m,year) for m in range(3)]
        att=engine.R['att_by_grade'][year-1960]
        for m in (1,2):
            start,end=engine.ends[m-1:m+1]
            series.append(100*sum(att[start:end])/(100*(end-start)))
        values.append(series)
    values=np.array(values)
    assert np.isfinite(values).all()
    result=[]
    for label,visible in [('sparse',mask),('annual',np.ones_like(mask))]:
        row=dict(world=world,seed=seed,arm=arm,calendar=code,coverage=label,warnings=len(warns))
        for j,k in enumerate(features):
            early=values[:10,j][visible[:10,j]];late=values[20:,j][visible[20:,j]]
            row[k]=late.mean()-early.mean() if len(early)*len(late) else np.nan
            row[k+'_counts']=f'{len(early)}/{len(late)}'
        result.append(row)
    return result

def score(data):
    out=[]
    for (coverage,world),test in data.groupby(['coverage','world']):
        train=data[(data.coverage==coverage)&(data.world!=world)&(data.arm!='outsider')]
        scale=train[features].std().replace(0,np.nan)
        centers=train.groupby('arm')[features].mean().reindex(arms)
        for _,r in test.iterrows():
            dist=((centers-r[features].astype(float))/scale).pow(2).mean(axis=1).dropna()
            pred=dist.idxmin() if len(dist) else 'unclassified'
            out.append(dict(**r.to_dict(),prediction=pred,hit=pred==('neither' if r.arm=='outsider' else r.arm)))
    return pd.DataFrame(out)
if __name__=='__main__':
    masks=calendars()
    tasks=[]
    for i,world in enumerate(world_names):
        for b in range(14):
            seed=(73100+b if b<10 else 73500+b-10)+100*i
            for arm in (arms if b<10 else ['outsider']):
                tasks.append((world,seed,arm,*masks[14*i+b]))
    with ProcessPoolExecutor(max_workers=4) as pool:
        data=pd.DataFrame([r for both in pool.map(simulate,tasks) for r in both])
    d=score(data)
    assert len(d)==264 and not d.duplicated(['coverage','world','seed','arm']).any()
    d.to_csv(here/'calls.csv',index=False)
    d.groupby(['coverage','arm','prediction']).size().rename('cases').to_csv(here/'confusions.csv')
    print(d.groupby(['coverage','arm']).hit.agg(['sum','count']).to_string())
