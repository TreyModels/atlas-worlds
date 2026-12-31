"""Recover earlier national outcomes using a later snapshot and subsequent changes."""
import argparse
import numpy as np
import pandas as pd
from model import root, targets, standardize, ridge, evaluate
from regular import smaller, predict


def panel(h):
    p = pd.read_csv(root/'panel.csv.gz').sort_values(['code','year']).reset_index(drop=True)
    assert p.groupby('code').year.diff().dropna().eq(1).all()
    v = p.select_dtypes(include='number').drop(columns='year')
    # Lagged birth series and constructed birth cohorts can contain early observations.
    v = v.loc[:,~v.columns.str.startswith('lag') & ~v.columns.str.contains('_birth_')]
    v = v.drop(columns=['upper_entry_pool','tertiary_entry_pool'])
    later = v.groupby(p.code).shift(-3) - v
    x = pd.concat([v, later.add_prefix('later_'), p[['year']]], axis=1)
    if h==20:
        # No subsequent observations exist for the last anchors.
        x = pd.concat([v,p[['year']]],axis=1)
    y = v[targets].groupby(p.code).shift(h) - v[targets]
    drift = -later[targets]*h/3
    return p,x,y,drift


def fit(p,x,y,h,train,val,seed):
    z,info = standardize(x,train)
    labels = y.to_numpy(float)
    keep = np.isfinite(labels[train]).sum(axis=0)>=40
    names = np.array(targets)[keep]
    labels = labels[:,keep]
    center = np.nanmean(labels[train],axis=0)
    scale = np.nanstd(labels[train],axis=0)
    scale = np.where(scale>1e-6,scale,1)
    norm = np.clip((labels-center)/scale,-5,5)
    weights,epochs = smaller(z[train],norm[train],(z[val],norm[val]),seed)
    model = dict(**info,targets=names,loc=center,scale=scale,epochs=epochs,
                 **{f'w{i}':w for i,w in enumerate(weights)})
    return model,z,norm,labels


def run(h):
    p,x,y,drift = panel(h)
    countries = np.random.default_rng(2026).permutation(sorted(p.code.unique()))
    folds = p.code.map({c:i%5 for i,c in enumerate(countries)})
    early = p.year-h
    cutoff = 2000 if h==20 else 2004
    rows = []
    for k in range(5):
        test = folds.eq(k) & early.between(1998,cutoff)
        allowed = early.gt(cutoff) & y.notna().any(axis=1)
        val = allowed & folds.eq((k+1)%5)
        train = allowed & ~val & folds.ne(k)
        assert not set(p.code[train|val]) & set(p.code[test])
        assert early[train|val].min()>early[test].max()
        m,z,norm,labels = fit(p,x,y,h,train,val,81+k)
        network = predict(z[test],[m[f'w{i}'] for i in range(4)])*m['scale']+m['loc']
        linear = ridge(z[train],norm[train],z[test])*m['scale']+m['loc']
        for j,name in enumerate(m['targets']):
            r = p.loc[test,['code','year','income_group']].copy()
            r['target_year'] = early[test]
            r['outcome'] = name
            r['base'] = p.loc[test,name]
            r['actual'] = y.loc[test,name]
            r['flat'] = 0.
            r['drift'] = drift.loc[test,name].fillna(0)
            r['network'] = network[:,j]
            r['ridge'] = linear[:,j]
            r['fold'] = k
            r['n_train'] = np.isfinite(labels[train,j]).sum()
            rows.append(r.dropna(subset=['actual']))
        print(h,k,m['epochs'],flush=True)
    result = pd.concat(rows,ignore_index=True)
    result['split'] = 'earlier'
    result['h'] = h
    result.to_csv(root/f'backcast_predictions_{h}.csv.gz',index=False,
                  compression={'method':'gzip','mtime':0},float_format='%.9g')
    scores = evaluate(result)
    scores.to_csv(root/f'backcast_scores_{h}.csv',index=False,float_format='%.9g')
    for scope,d in scores.groupby('scope'):
        both = np.logical_and.reduce([(d['q_'+c]<.05)&(d['vs_'+c]<0) for c in ['flat','drift','ridge']])
        print(scope,len(d),d[['vs_flat','vs_drift','vs_ridge']].lt(0).sum().to_list(),
              list(d.loc[both,'outcome']),flush=True)
    # Refit after testing, retaining a separate validation fold.
    allowed = y.notna().any(axis=1)
    model,_,_,_ = fit(p,x,y,h,allowed&folds.ne(1),allowed&folds.eq(1),81)
    np.savez_compressed(root/f'backcast_{h}.npz',**model)


def reconstruct(country,year,h):
    p,x,_,_ = panel(h)
    select = p.code.eq(country)&p.year.eq(year)
    if select.sum()!=1 or year-h<p.year.min():
        raise ValueError('Choose an observed country and a target year within the panel.')
    with np.load(root/f'backcast_{h}.npz',allow_pickle=False) as m:
        a = x.loc[select,m['names'].tolist()].to_numpy(float)
        z = np.clip((a-m['mean'])/m['sd'],-5,5)
        z = np.column_stack([np.nan_to_num(z),np.isnan(z)[:,m['mask']].astype(float)])
        change = predict(z,[m[f'w{i}'] for i in range(4)])[0]*m['scale']+m['loc']
        base = p.loc[select,m['targets'].tolist()].iloc[0].to_numpy()
        result = pd.DataFrame(dict(outcome=m['targets'],base=base,change=change,estimate=base+change))
    result['country'] = country
    result['year'] = year
    result['target_year'] = year-h
    scores = pd.read_csv(root/f'backcast_scores_{h}.csv').query("scope=='all'")
    return result.dropna(subset=['base']).merge(scores[['outcome','network','countries']],how='left').rename(
        columns={'network':'holdout_MAE'})


if __name__=='__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('horizon',type=int,choices=[3,5,10,20])
    parser.add_argument('--country')
    parser.add_argument('--year',type=int,default=2024)
    args = parser.parse_args()
    if args.country:
        print(reconstruct(args.country.upper(),args.year,args.horizon).round(3).to_string(index=False))
    else:
        run(args.horizon)
