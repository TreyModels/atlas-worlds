"""Local aggregate-only F14 income/wealth comparison. No individual records are emitted."""
import argparse
import json
import sys
from pathlib import Path
import numpy as np
import pandas as pd
import traceback

import cfps_export_v14 as exporter

ns = vars(exporter)
cc = exporter.cc

def summarize(D, W, rank, base, paired=None):
    y = D['k_acad_past_junior'].to_numpy(float)
    if (base & np.isfinite(y) & np.isfinite(rank)).sum() < 150:
        return {'suppressed': 'insufficient sample'}
    G = ns['income_groups'](rank, W, base)
    counts = [ns['n_g'](y, base, G[k][:,0]) for k in ('bottom40','mid20','top40')]
    if min(counts) < 30:
        return {'suppressed': 'group below 30'}
    B = ns['Block']()
    b = ns['wm_g'](y,W,base,G['bottom40'])
    t = ns['wm_g'](y,W,base,G['top40'])
    B.add('bottom40', b, min(counts))
    B.add('top40', t, min(counts))
    B.add('probit_gap40', ns['probit'](t)-ns['probit'](b), min(counts))
    if paired is not None:
        other = ns['income_groups'](paired,W,base)
        n = min(ns['n_g'](y,base,other[k][:,0]) for k in ('bottom40','mid20','top40'))
        if n >= 30:
            pb = ns['wm_g'](y,W,base,other['bottom40'])
            pt = ns['wm_g'](y,W,base,other['top40'])
            B.add('wealth_minus_income_gap', ns['probit'](t)-ns['probit'](b)-ns['probit'](pt)+ns['probit'](pb), min(n,min(counts)))
    result = B.out()['stats']
    result['counts'] = {'total_eligible': cc.rn(int((base & np.isfinite(y) & np.isfinite(rank)).sum())),
                        'bottom40': cc.rn(counts[0]), 'middle20': cc.rn(counts[1]), 'top40': cc.rn(counts[2])}
    return result

def rank_corr(wealth,income,W,common):
    # Weighted percentile midranks; compute within each replicate's eligible age/geography sample.
    if common.sum() < 150:
        return {'suppressed': 'insufficient sample'}
    w = W[common]
    def ranks(x):
        values, inverse = np.unique(x[common],return_inverse=True)
        mass = np.zeros((len(values),w.shape[1]))
        np.add.at(mass,inverse,w)
        return ((np.cumsum(mass,axis=0)-mass/2)/mass.sum(axis=0))[inverse]
    x,y = ranks(wealth),ranks(income)
    cov = ((x-.5)*(y-.5)*w).sum(axis=0)
    r = cov / np.sqrt((((x-.5)**2*w).sum(axis=0))*(((y-.5)**2*w).sum(axis=0)))
    B = ns['Block']()
    B.add('weighted_spearman',r,common.sum())
    return B.out()['stats']

def wave(data, year, replicates):
    D, _ = cc.build(data, year)
    X = ns['extras'](data, year)
    for c in ('psu','subpopulation'):
        D[c] = X[c].reindex(D.index)
    fid = f'fid{str(year)[2:]}'
    F = cc.read(cc.find(data,year,'famecon'), {fid,'total_asset',f'familysize{str(year)[2:]}'}).dropna(subset=[fid]).drop_duplicates(fid).set_index(fid)
    wealth = D['fid'].map(F['total_asset']).to_numpy(float)
    income = D['linc'].to_numpy(float)
    if D['psu'].notna().mean() > .95:
        clusters, strata = D['psu'].fillna(-1), D['subpopulation']
    else:
        clusters, strata = D['fid'].fillna(-1), pd.Series(0,index=D.index)
    w = D['w'].to_numpy(float)
    W = np.column_stack([w,w[:,None]*ns['replicate_factors'](clusters.to_numpy(),strata.to_numpy(),replicates,year)])
    age = D['age'].between(16,18).to_numpy()
    urban = D['urban'].to_numpy(float)==1
    result = {}
    for name, geo in [('national', np.ones(len(D),bool)),('urban', urban)]:
        base = age & geo
        common = base & np.isfinite(wealth) & np.isfinite(income)
        result[name] = {
            'income_original': summarize(D,W,income,base),
            'income_common': summarize(D,W,income,common),
            'wealth_common': summarize(D,W,wealth,common,paired=income),
            'wealth_all': summarize(D,W,wealth,base),
            'wealth_income_rank_correlation': rank_corr(wealth,income,W,common),
        }
    return result

if __name__ == '__main__':
    p=argparse.ArgumentParser()
    p.add_argument('--data',required=True)
    p.add_argument('--out',required=True)
    a=p.parse_args()
    res={}
    for yr in (2020,2022):
        try:
            res[yr]=wave(a.data,yr,400)
            print(yr,'aggregates complete',flush=True)
        except Exception as e:
            res[yr]={'error':type(e).__name__,'line':traceback.extract_tb(e.__traceback__)[-1].lineno}
            print(yr,res[yr],flush=True)
    Path(a.out).write_text(json.dumps(res,indent=2))
