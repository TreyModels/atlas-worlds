"""Survey, milestone and starting-level checks using published aggregate inputs."""
from pathlib import Path
import itertools
import sys

import numpy as np
import pandas as pd
from scipy.spatial.distance import cdist
from analysis import OUT, groups, silhouette, arand, save

prior = OUT.parent/'comparative-transitions-dec26'
f = pd.read_csv(OUT/'country_groups.csv').set_index('country')
cols = [c for c in f if c.startswith('stage')]
x = f[cols].copy()
for col in cols:
    stage = int(col[5])
    base = f[f'baseline_{stage}'].copy()
    if col.endswith('2014'):
        base += 7*f[f'stage{stage}_2000_2007']
    x[col] -= np.polyval(np.polyfit(base,x[col],2),base)
rows = []
members = pd.DataFrame(index=f.index)
for descriptor, features in [('rates',f[cols]),('baseline_adjusted',x)]:
    z = ((features-features.mean())/features.std()).values
    for k in range(2,7):
        g = groups(z,k)
        members[f'{descriptor}_{k}'] = g+1
        rows.append(dict(features=descriptor,k=k,silhouette=silhouette(z,g),
                         agreement_with_original_two=arand(g,f.group.to_numpy()),
                         smallest=np.bincount(g).min()))
save(rows,'baseline_checks.csv')
save(members.reset_index(),'alternative_memberships.csv')
rows = []
for group,q in f.groupby('group'):
    scaled = (f[cols]-f[cols].mean())/f[cols].std()
    subs = scaled.loc[q.index]
    typical = subs.index[np.argsort(cdist(subs,[subs.mean()]).ravel())[:5]]
    for stage in (1,2,3):
        out = q[f'later_{stage}']
        pred = q[f'stage{stage}_2007_2014']
        for method, forecast in [('own_recent_rate',pred),('group_recent_mean',pred.mean()),
                                 ('all_recent_mean',f[f'stage{stage}_2007_2014'].mean())]:
            rows.append(dict(group=group,stage=stage,benchmark=method,n=out.count(),
                             mae=(out-forecast).abs().mean(),central_members=' '.join(typical)))
save(rows,'future_checks.csv')
d = pd.read_csv(prior/'historical_country_transitions.csv').query("sex=='MF'")
rows = []
for (level,cut),q in d.groupby(['level','threshold']):
    for date in (1990,2000):
        bounded=q[q.status.eq('bounded')]
        rows.append(dict(level=level,threshold=cut,goal=date,bounded=len(bounded),
                         reached_pre_goal=(bounded.first_above<date).sum(),
                         bracket_touches_goal=((bounded.last_below<=date)&(bounded.first_above>=date)).sum(),
                         strictly_later=(bounded.last_below>date).sum(),
                         starts_above=q.status.eq('starts_above').sum()))
save(rows,'milestone_timing.csv')
w = pd.read_csv(prior/'wealth_survey_observations.csv')
w['program'] = w.source.str.upper().str.extract(r'\b(DHS|MICS)\b')
rows = []
for (country,level),q in w.groupby(['COUNTRY_ID','level']):
    choices=[]
    for prog,g in q.dropna(subset=['program']).groupby('program'):
        for a,b,c in itertools.combinations(g.sort_values('YEAR').itertuples(),3):
            if abs(b.YEAR-2015)>2 or c.YEAR>2024 or len({a.source,b.source,c.source})<3:continue
            if not (3<=b.YEAR-a.YEAR<=10 and 3<=c.YEAR-b.YEAR<=10):continue
            # Prefer central survey nearest 2015, then endpoints nearest 2008/2022.
            rank=(abs(b.YEAR-2015),abs(a.YEAR-2008)+abs(c.YEAR-2022),a.YEAR,b.YEAR,c.YEAR,prog)
            choices.append((rank,a,b,c))
    if choices:
        _,a,b,c=min(choices,key=lambda t:t[0])
        rows.append(dict(country=country,level=level,program=b.program,start=a.YEAR,center=b.YEAR,end=c.YEAR,
                         before=(b.national-a.national)/(b.YEAR-a.YEAR),after=(c.national-b.national)/(c.YEAR-b.YEAR)))
r=pd.DataFrame(rows)
r['change']=r.after-r.before
save(r,'direct_survey_check.csv')
print(r.groupby('level').change.agg(['count','mean','median']))

# Track the seven-member exploratory residual cluster in country subsamples.
adj=((x-x.mean())/x.std()).values
base=groups(adj,3)
small=np.bincount(base).argmin()
rng=np.random.default_rng(20261226)
stability=[]
for draw in range(200):
    ids=rng.choice(len(f),round(.8*len(f)),replace=False)
    g=groups(adj[ids],3)
    a=base[ids]==small
    stability.append(max((a & (g==j)).sum()/(a | (g==j)).sum() for j in np.unique(g)))
save([dict(draw=i,jaccard=s) for i,s in enumerate(stability)],'residual_group_stability.csv')
print('Residual group median Jaccard:', np.median(stability))
