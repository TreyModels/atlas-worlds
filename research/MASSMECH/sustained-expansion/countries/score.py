"""Score predictions on disk. All losses weight countries equally."""
import sys
sys.dont_write_bytecode = True
from forecast import HERE, SEED, ACTORS, MODELS, COUNTRY, TIME, save, np, pd

def by_country(d,models):
    errors = d[models].sub(d.actual,axis='index')
    assert np.isfinite(errors).all(axis=None)
    mae = errors.abs().groupby(d.code).mean()
    mse = errors.pow(2).groupby(d.code).mean()
    bias = errors.groupby(d.code).mean()
    return mae,mse,bias

def meta(d):
    return dict(stage=d.stage.iat[0],case=d.case.iat[0],split=d.split.iat[0])

def score(d):
    models = ['zero','trend','own','with_E'] if d.case.iat[0].startswith('reverse_') else MODELS
    mae,mse,bias = by_country(d,models)
    m = meta(d)
    country = mae.assign(**m,rows=d.groupby('code').size()).reset_index()
    out = []
    for model in models:
        row = dict(**m,model=model,systems=len(mae),rows=len(d),first=d.origin.min(),last=d.origin.max())
        if len(mae)>=15:
            row.update(mae=mae[model].mean(),rmse=np.sqrt(mse[model].mean()),
                       mean_signed=bias[model].mean())
        out.append(row)
    return out,country

def paired(d,rng):
    reverse = d.case.iat[0].startswith('reverse_')
    if reverse:
        models,comparisons,challenger = ['own','with_E'],['own'],'with_E'
    else:
        models,comparisons,challenger = MODELS,['B','A','zero','trend','squares'],'M'
    mae = by_country(d,models)[0]
    n = len(mae)
    if n<15:
        return []
    differences = (mae[comparisons].sub(mae[challenger],axis=0)).to_numpy()
    sims = differences[rng.integers(0,n,(20000,n))].mean(axis=1)
    results = []
    for j,reference in enumerate(comparisons):
        vals = differences[:,j]
        lo,hi = np.quantile(sims[:,j],[.025,.975])
        row = dict(**meta(d),challenger=challenger,reference=reference,systems=n,rows=len(d),
                   reference_mae=mae[reference].mean(),challenger_mae=mae[challenger].mean(),
                   gain=vals.mean(),gain_pct=100*vals.mean()/mae[reference].mean(),
                   wins=int((vals>0).sum()),losses=int((vals<0).sum()),ties=int((vals==0).sum()),
                   median_gain=np.median(vals),lo95=lo,hi95=hi)
        if row['split']==COUNTRY and row['case']=='levels' and reference in ('A','B'):
            row['lo_adjusted'],row['hi_adjusted'] = np.quantile(sims[:,j],[.025/6,1-.025/6])
        results.append(row)
    return results

def breakdown(d):
    out = []
    for c in ['region','band','block']:
        for label,q in d.groupby(c):
            modes = ['only'] if c=='band' else ['only','omit']
            for mode in modes:
                part = q if mode=='only' else d[d[c]!=label]
                n = part.code.nunique()
                row = dict(**meta(d),partition=c,label=label,analysis=mode,systems=n,rows=len(part))
                if n>=8 and len(part)>=12:
                    m = by_country(part,MODELS)[0].mean()
                    row.update(**m.to_dict(),gain_vs_B=m.B-m.M,gain_vs_A=m.A-m.M)
                out.append(row)
    return out

def mask_scores():
    m = pd.read_csv(HERE/'masked.csv')
    m['abs'] = (m.pred-m.truth).abs()
    m['naive_abs'] = (m.donor_mean-m.truth).abs()
    m['cover'] = (m.truth>=m.q05)&(m.truth<=m.q95)
    m['block'] = 2013 + 3*((m.origin-2013)//3)
    results = []
    for k,d in m.groupby(['stage','actor']):
        parts = [('all','all',d)]
        for key in ['block','region']:
            parts.extend([(key,j,t) for j,t in d.groupby(key)])
        for dim,label,p in parts:
            n = p.code.nunique()
            z = dict(stage=k[0],actor=k[1],partition=dim,label=label,systems=n,rows=len(p))
            if n>=8 and len(p)>=12:
                avg = p.groupby('code')[['abs','naive_abs','cover']].mean().mean()
                z.update(mae=avg['abs'],mean_reference_mae=avg.naive_abs,
                         ratio=avg['abs']/avg.naive_abs,draw_range_coverage=avg.cover)
            results.append(z)
    save(pd.DataFrame(results),'masked_summary')

def main():
    pred = pd.read_csv(HERE/'predictions.csv')
    pred['block'] = 2013 + 3*((pred.origin-2013)//3)
    scores,clusters,gains,breaks = [],[],[],[]
    rng = np.random.default_rng(SEED)
    groups = list(pred.groupby(['stage','case','split'],sort=True))
    # Draw primary comparisons first, lexical stage order and country order, then diagnostics.
    groups.sort(key=lambda pair:pair[0][1:]!=('levels',COUNTRY))
    for key,d in groups:
        s,c = score(d)
        scores.extend(s)
        clusters.append(c)
        gains.extend(paired(d,rng))
        if key[1:]==('levels',COUNTRY):
            breaks.extend(breakdown(d))
    scores,gains,breaks = map(pd.DataFrame,(scores,gains,breaks))
    save(scores,'scores')
    save(pd.concat(clusters,ignore_index=True),'country_mae')
    save(gains,'paired')
    save(breaks,'breakdown')
    mask_scores()
    decisions = []
    for stage,q in gains[gains.case.eq('levels')].groupby('stage'):
        a = q[q.split.eq(COUNTRY)].set_index('reference')
        t = q[q.split.eq(TIME)].set_index('reference')
        m = a.loc[['A','B']]
        criteria = {'intervals_positive':bool((m.lo_adjusted>0).all()),
                    'both_at_least_5pct':bool((m.gain_pct>=5).all()),
                    'beats_naive':bool((a.loc[['zero','trend'],'gain']>0).all()),
                    'time_gains_positive':bool((t.loc[['A','B'],'gain']>0).all())}
        decisions.append(dict(stage=stage,**criteria,support=all(criteria.values())))
    save(pd.DataFrame(decisions),'decisions')
    print(scores[scores.case.eq('levels')].pivot(index=['stage','split'],columns='model',values='mae')[MODELS].round(3).to_string())
    print(gains[gains.reference.isin(['B','A','own'])].round(4).to_string(index=False))
    print(pd.DataFrame(decisions).to_string(index=False))

if __name__=='__main__':
    main()
