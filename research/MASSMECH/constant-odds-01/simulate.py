"""Run the frozen paper 01 comparison on published WIDE cells."""
import os
for key in ('OPENBLAS_NUM_THREADS','MKL_NUM_THREADS','OMP_NUM_THREADS','VECLIB_MAXIMUM_THREADS','NUMEXPR_NUM_THREADS'):
    os.environ[key] = '1'
import sys
import json
import platform
import numpy as np
import pandas as pd
import scipy
from scipy.stats import binom
from scipy.special import ndtr, ndtri
from fit import fit
from prepare import HERE, verify

PROTOCOL = 'a639a8d8fea0e3b7d8ec0b858b3b2518db8979ff9cb7b68043c4e67357eb3f07'
BLOCKS, SIZE = 20, 2000
SCENARIOS = [
    # Name, effective base divisor, calibration, Gaussian common factor sign for rich
    ('half', 2, 'pooled', 0),
    ('full', 1, 'pooled', 0),
    ('quarter', 4, 'pooled', 0),
    ('baseline', 2, 'first', 0),
    ('shared', 2, 'pooled', 1),
    ('opposing', 2, 'pooled', -1),
]
OBS = {'MICS':(29, 11, 11, 17, 7, 1, 10, 20),
       'outside':(23, 7, 7, 16, 5, 1, 7, 17),
       'DHS':(33, 24, 23, 9, 19, 0, 27, 24)}


def published(k, n):
    """Integer ten-thousandths, with ties to even using exact remainders."""
    a, r = np.divmod(10000 * k, n)
    return a + ((2*r > n) | ((2*r == n) & (a % 2 == 1)))


def classify(ticks):
    """Inputs [panel, country, date, quintile]. Group proportions have denominator 20000."""
    assert ticks.dtype == np.int64 and ticks.min() >= 0 and ticks.max() <= 10000
    p, r, u, v = ticks.reshape(*ticks.shape[:2],4,2).sum(-1).transpose(2,0,1)
    d = 20000
    valid = (np.minimum.reduce([p,r,u,v]) > 0) & (np.maximum.reduce([p,r,u,v]) < d)
    wider = (v-u) > (r-p)
    # Exact OR comparison by cross multiplication. 20000**4 < 2**63.
    down = valid & (v*(d-u)*p*(d-r) < r*(d-p)*u*(d-v))
    low = p < 1000
    reversal = wider & down
    return dict(low=low, finite=valid, finite_low=valid & low, finite_high=valid & ~low,
                wider=wider, wider_finite=wider & valid, odds_down=down,
                reversal=reversal, reversal_low=reversal & low, reversal_high=reversal & ~low)


def panel(c, mask):
    a = {k: v[:,mask].sum(axis=1) for k,v in c.items()}
    a['high'] = mask.sum() - a['low']
    a['excluded'] = mask.sum() - a['finite']
    a['numerator'] = a['reversal_low']*a['finite_high'] - a['reversal_high']*a['finite_low']
    a['denominator'] = a['finite_low']*a['finite_high']
    for band in ['low','high']:
        n, d = a['reversal_'+band], a['finite_'+band]
        a['rate_'+band] = np.divide(n,d,where=d>0,out=np.full(d.shape,np.nan))
    n, d = a['numerator'], a['denominator']
    a['difference'] = np.divide(n,d,where=d>0,out=np.full(d.shape,np.nan))
    return pd.DataFrame(a)


def observed(sub, old, programme):
    names = sub.iso.unique()
    masks = {programme: np.ones(len(names), dtype=bool)}
    if programme == 'MICS':
        masks['outside'] = ~np.isin(names,old)
    p = sub.p.to_numpy().reshape(1,len(names),2,4)
    ticks = np.rint(p*10000).astype(np.int64)
    np.testing.assert_allclose(ticks/10000,p,atol=1e-12,rtol=0)
    c = classify(ticks)
    observed_rows = {}
    for sample, mask in masks.items():
        a = panel(c,mask).iloc[0]
        assert (mask.sum(),a.low,a.finite_low,a.finite_high,a.reversal_low,
                a.reversal_high,a.wider,a.odds_down) == OBS[sample], sample
        observed_rows[sample] = a
    return names,masks,observed_rows,c


def cdf_tables(m, latent):
    """Inverse CDF lookup tables for the dependent scenarios."""
    tables = []
    for n, p in zip(m.ravel(),latent.ravel()):
        cdf = binom.cdf(np.arange(n+1),n,p)
        assert cdf[-1] == 1 and np.all(np.diff(cdf) >= 0)
        tables.append(cdf)
    return tables


def draw(m, latent, sign, tables, seed):
    rng = np.random.Generator(np.random.PCG64(seed))
    shape = (SIZE,*latent.shape)
    if sign == 0:
        counts = rng.binomial(m, latent, size=shape)
    else:
        common = rng.standard_normal((*shape[:-1],1))
        z = np.sqrt(.3)*common*np.array([1,1,sign,sign]) + np.sqrt(.7)*rng.standard_normal(shape)
        u = ndtr(z).reshape(SIZE,-1)
        counts = np.empty_like(u,dtype=np.int64)
        for i, cdf in enumerate(tables):
            counts[:,i] = np.searchsorted(cdf,u[:,i],side='left')
        counts = counts.reshape(shape)
    assert np.all((counts >= 0) & (counts <= m))
    return classify(published(counts,m))


def tail_record(hits, n):
    """Binomial numerical uncertainty for independent simulation draws."""
    z = ndtri(.975)
    p = hits/n
    center = (hits + z*z/2)/(n + z*z)
    radius = z*np.sqrt(n*p*(1-p) + z*z/4)/(n+z*z)
    return dict(hits=hits,tail=p,mcse_tail=np.sqrt(p*(1-p)/n),
                wilson_low=max(0,center-radius),wilson_high=min(1,center+radius))


def summarize(scenario, sample, b, ref, summaries, blocks, hist):
    rows = pd.concat(b,ignore_index=True)
    keys = dict(scenario=scenario, sample=sample)
    for k in rows:
        if k in ('numerator','denominator'):
            continue
        ok = rows[k].notna().to_numpy()
        v = rows[k].to_numpy()[ok]
        d = dict(**keys,stat=k,observed=ref[k],draws=len(v),undefined=len(rows)-len(v),
                 mean=v.mean(),sd=v.std(ddof=1),mcse_mean=v.std(ddof=1)/np.sqrt(len(v)))
        d['p025'], d['median'], d['p975'] = np.quantile(v,[.025,.5,.975], method='inverted_cdf')
        if k in ('difference','reversal_low','reversal'):
            if k == 'difference':
                # Ensure all ties count, regardless of representation of the fractions.
                hits = rows.numerator*int(ref.denominator) >= rows.denominator*int(ref.numerator)
                hits = hits.to_numpy() & ok
            else:
                hits = rows[k].to_numpy() >= ref[k]
            d.update(tail_record(hits.sum(), len(v)))
            for j, part in enumerate(b):
                ix = slice(j*SIZE, (j+1)*SIZE)
                blocks.append(dict(**keys,stat=k,block=j,draws=ok[ix].sum(),
                                   mean=part[k].mean(),hits=hits[ix].sum(),tail=hits[ix].sum()/ok[ix].sum()))
        summaries.append(d)
    # Joint table preserves all four band counts, both denominators and the exact difference.
    cols = ['low','finite_low','finite_high','reversal_low','reversal_high','numerator','denominator']
    table = rows.groupby(cols).size().reset_index(name='frequency')
    assert table.frequency.sum() == BLOCKS*SIZE
    hist.append(table.assign(**keys))


def run(check_only=False):
    if not __debug__:
        raise RuntimeError('Enable assertions')
    verify(HERE/'PROTOCOL.md', PROTOCOL)
    fitted = fit()
    old = fitted.loc[fitted.survey == 'DHS','iso'].unique()
    summaries, blocks, hist, countries = [], [], [], []
    plans = []
    for idx, (scenario,divisor,method,sign) in enumerate(SCENARIOS):
        for j,s in enumerate(('MICS','DHS')):
            sub = fitted[(fitted.survey == s) & (fitted.calibration == method)]
            names, masks, refs, observed_c = observed(sub,old,s)
            latent = sub.latent.to_numpy().reshape(len(names),2,4)
            m = (sub.n.to_numpy().reshape(latent.shape) + divisor//2)//divisor
            tables = cdf_tables(m,latent) if sign else None
            plans.append((idx,scenario,j,s,names,masks,refs,observed_c,latent,m,sign,tables))
    print('All cells, fitted values, selected samples and observed counts checked.',flush=True)
    if check_only:
        return
    for idx,scenario,j,s,names,masks,refs,observed_c,latent,m,sign,tables in plans:
        records = {k: [] for k in masks}
        tally = {k: np.zeros(len(names),dtype=np.int64) for k in observed_c}
        for block in range(BLOCKS):
            c = draw(m,latent,sign,tables,[291201,idx,block,j])
            for k,flags in c.items():
                tally[k] += flags.sum(axis=0)
            for sample, mask in masks.items():
                records[sample].append(panel(c,mask))
        for sample in masks:
            summarize(scenario,sample,records[sample],refs[sample],summaries,blocks,hist)
        for i,iso in enumerate(names):
            row = dict(scenario=scenario,survey=s,iso=iso,draws=BLOCKS*SIZE)
            for k,counts in tally.items():
                p = counts[i]/(BLOCKS*SIZE)
                row['observed_'+k] = int(observed_c[k][0,i])
                row['p_'+k] = p
                row['mcse_'+k] = np.sqrt(p*(1-p)/(BLOCKS*SIZE))
            countries.append(row)
        print('Completed', scenario, s, flush=True)
    for name, data in [('summary',summaries),('blocks',blocks),('country',countries),
                       ('joint',pd.concat(hist,ignore_index=True))]:
        pd.DataFrame(data).to_csv(HERE/(name+'.csv'),index=False,float_format='%.15g')
    info = dict(python=platform.python_version(),numpy=np.__version__,scipy=scipy.__version__,
                pandas=pd.__version__,blocks=BLOCKS,panels_per_block=SIZE,scenarios=SCENARIOS,
                protocol_sha256=PROTOCOL,seed='[291201,scenario,block,programme] PCG64')
    (HERE/'run.json').write_text(json.dumps(info,indent=2)+'\n')


if __name__ == '__main__':
    if sys.argv[1:] not in (['--check'],['--run']):
        raise SystemExit('Select --check (deterministic) or --run (simulation).')
    run(sys.argv[1] == '--check')
