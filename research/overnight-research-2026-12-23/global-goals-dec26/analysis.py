"""Global agenda dates and empirical completion trajectories. Run with the Atlas input directory."""
from pathlib import Path
import argparse
from zipfile import ZipFile
import hashlib
import json

import numpy as np
import pandas as pd
from scipy.cluster.hierarchy import linkage, cut_tree
from scipy.spatial.distance import cdist
from scipy.special import comb

OUT = Path(__file__).resolve().parent
rng = np.random.default_rng(20261226)


def save(rows, name):
    pd.DataFrame(rows).to_csv(OUT/name, index=False, float_format='%.5f')


def extract(path, member, keys):
    with ZipFile(path) as z, z.open(member) as f:
        chunks = pd.read_csv(f, chunksize=200000, usecols=['INDICATOR_ID','COUNTRY_ID','YEAR','VALUE'],
                             dtype={'INDICATOR_ID':str})
        d = pd.concat([x[x.INDICATOR_ID.isin(keys)] for x in chunks])
    return d.pivot(index='COUNTRY_ID',columns=['INDICATOR_ID','YEAR'],values='VALUE')


def slopes(panel, series, center, width):
    years = [center-width, center, center+width]
    q = panel[series].reindex(columns=years).dropna()
    return pd.DataFrame({'before':(q[center]-q[years[0]])/width,
                         'after':(q[years[2]]-q[center])/width, 'start':q[center]})


def arand(a,b):
    n = pd.crosstab(a,b).values
    pairs = comb(n,2).sum()
    rows, cols = comb(n.sum(1),2).sum(), comb(n.sum(0),2).sum()
    chance = rows*cols/comb(n.sum(),2)
    return (pairs-chance)/((rows+cols)/2-chance)


def groups(x,k):
    return cut_tree(linkage(x,method='ward'),n_clusters=k).ravel()


def silhouette(x,g):
    dist = cdist(x,x)
    means = np.column_stack([dist[:,g==j].mean(1) for j in range(g.max()+1)])
    n = np.bincount(g)[g]
    a = means[np.arange(len(g)),g]*n/np.maximum(n-1,1)
    means[np.arange(len(g)),g] = np.inf
    b = means.min(1)
    return np.where(n>1,(b-a)/np.maximum(b,a),0).mean()


def trajectories(p):
    features = {}
    for stage in (1,2,3):
        q = p[f'CR.MOD.{stage}']
        for y0,y1 in ((2000,2007),(2007,2014)):
            features[f'stage{stage}_{y0}_{y1}'] = (q[y1]-q[y0])/(y1-y0)
    f = pd.DataFrame(features).dropna()
    x = ((f-f.mean())/f.std()).values
    diagnostics, partitions = [], {}
    for k in range(2,7):
        g = groups(x,k)
        partitions[k] = g
        ari = []
        for _ in range(100):
            ids = rng.choice(len(g),int(.8*len(g)),replace=False)
            ari.append(arand(g[ids],groups(x[ids],k)))
        diagnostics.append(dict(k=k,silhouette=silhouette(x,g),median_resample_ARI=np.median(ari),
                                smallest=np.bincount(g).min()))
    best = max(diagnostics,key=lambda r:r['silhouette'])
    k = best['k']
    # A single continuous population with the empirical covariance can also be partitioned.
    null = []
    for _ in range(100):
        sim = rng.multivariate_normal(np.zeros(x.shape[1]),np.cov(x.T),size=len(x))
        null.append(max(silhouette(sim,groups(sim,j)) for j in range(2,7)))
    save(diagnostics,'cluster_checks.csv')
    f['group'] = partitions[k]+1
    f['country'] = f.index
    for j in (1,2,3):
        q = p[f'CR.MOD.{j}']
        f[f'baseline_{j}'] = q[2000]
        f[f'later_{j}'] = (q[2019]-q[2015])/4
    save(f,'country_groups.csv')
    profiles = f.groupby('group').median(numeric_only=True)
    profiles['countries'] = f.groupby('group').size()
    save(profiles.reset_index(),'group_profiles.csv')
    return dict(n=len(f),selected_k=k,silhouette=best['silhouette'],null_median=np.median(null),
                null95=np.quantile(null,.95),null_at_least_observed=sum(float(a>=best['silhouette']) for a in null))


def main(raw):
    hist = raw/'education-onset/history/LeeLee_v1.dta'
    archive = raw/'comparative-transitions-dec26/sdg202611.zip'
    opri = raw/'astra-inputs/OPRI-202602.zip'
    h = pd.read_stata(hist,convert_categoricals=False).query("sex=='MF'")
    histpanel = h.pivot(index='country',columns='year',values=['pri','sec','ter'])
    completion = extract(archive,'SDG_DATA_NATIONAL.csv',[f'CR.MOD.{i}' for i in (1,2,3)]+['GER.5T8'])
    ger = extract(opri,'OPRI_DATA_NATIONAL.csv',['GER.1','GER.2T3'])
    summaries, dates = [], []
    def record(scope,source,series,year,width,s):
        if s.empty: return
        change = s.after-s.before
        summaries.append(dict(sample=scope,source=source,series=series,year=year,width=width,n=len(s),
                              mean_pre=s.before.mean(),mean_post=s.after.mean(),mean_change=change.mean(),
                              median_change=change.median(),pct_accelerated=100*change.gt(0).mean()))
    for source,panel,keys,years,widths,step in [
        ('historical_adjusted_enrolment',histpanel,['pri','sec','ter'],[1990,2000],[5,10],5),
        ('UIS_gross_enrolment',ger,['GER.1','GER.2T3'],[1990,2000,2015],[4,7],1),
        ('UIS_tertiary_gross',completion,['GER.5T8'],[2000,2015],[4,7],1),
        ('UIS_modelled_completion',completion,[f'CR.MOD.{i}' for i in (1,2,3)],[2000,2015],[4,7],1)]:
        for series in keys:
            for year in years:
                for w in widths:
                    s = slopes(panel,series,year,w)
                    record('available',source,series,year,w,s)
                    record('below90_at_goal',source,series,year,w,s[s.start<90])
                    for lag in ([3] if step==1 else [5]):
                        later = slopes(panel,series,year+lag,w)
                        idx = s.index.intersection(later.index)
                        record('lag_comparison_at_goal',source,series,year,w,s.loc[idx])
                        record('lag_comparison_delayed',source,series,year,w,later.loc[idx])
                    # Nearby candidate dates on identical country support across all five dates.
                    grid = {t:slopes(panel,series,t,w) for t in range(year-2*step,year+2*step+1,step)}
                    idx = s.index
                    for t in grid: idx = idx.intersection(grid[t].index)
                    if len(idx)>=10:
                        for t,v in grid.items():
                            delta=(v.after-v.before).loc[idx]
                            dates.append(dict(source=source,series=series,goal=year,width=w,date=t,n=len(idx),
                                              mean_change=delta.mean()))
    save(summaries,'goal_timing.csv')
    save(dates,'neighbor_dates.csv')
    info = trajectories(completion)
    # On identical support compare completion-only groups with added tertiary GER slopes.
    f = pd.read_csv(OUT/'country_groups.csv').set_index('country')
    features = f.filter(regex='^stage').copy()
    for y in [2000,2007]:
        features[f'tertiary_{y}']=(completion['GER.5T8'][y+7]-completion['GER.5T8'][y])/7
    features=features.dropna()
    z=((features-features.mean())/features.std()).to_numpy()
    comparisons=[]
    for k in range(2,6):
        g=groups(z,k)
        comparisons.append(dict(k=k,n=len(z),silhouette=silhouette(z,g),
                                agreement_same_support=arand(groups(z[:,:6],k),g)))
        features[f'group_{k}']=g+1
    save(comparisons,'tertiary_group_checks.csv')
    save(features.reset_index(),'tertiary_group_members.csv')
    info['sha256'] = {p.name:hashlib.sha256(p.read_bytes()).hexdigest() for p in (archive,hist,opri)}
    (OUT/'run.json').write_text(json.dumps(info,indent=2)+'\n')


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('input_directory',type=Path)
    main(parser.parse_args().input_directory)
