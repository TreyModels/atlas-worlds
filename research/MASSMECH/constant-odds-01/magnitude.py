"""Separate magnitude check for paper 01. All inputs are published survey aggregates."""
from pathlib import Path
from hashlib import sha256
import numpy as np
import pandas as pd
from scipy.optimize import brentq
from scipy.stats import binomtest

HERE = Path(__file__).resolve().parent
D = 20_000  # sum of two quintile rates reported to four decimals
NAMES = ('mean_excess_pp', 'at_least_1pp', 'reversals', 'difference_pp')


def half(m, k):
    a = m * (1-m)
    return 2*k*a / (1+np.sqrt(np.maximum(0., 1-4*k*k*a)))


def constrained(z):
    """Two dates, equal weight on each of the four group proportions."""
    m = z.mean(axis=1)
    k = brentq(lambda t: half(m, t).sum() - (z[:, 1] - m).sum(), -1., 1., xtol=1e-14)
    h = half(m, k)
    return np.stack([m-h, m+h], axis=1)


def score(x):
    """Array shape (draws, systems, dates, 2 groups, 2 quintiles)."""
    z = x.sum(axis=-1)
    (p, r), (q, s) = z.transpose(2, 3, 0, 1)
    finite = ((z > 0) & (z < D)).all(axis=(-1, -2))
    # Exact comparisons at published precision, including all ties. D^4 fits int64.
    reverse = finite & ((s-q) > (r-p)) & (s*(D-q)*p*(D-r) < r*(D-p)*q*(D-s))
    den = (p+r)*D-2*p*r
    k = np.divide((r-p)*D, den, where=finite, out=np.zeros(p.shape))
    m = (s+q)/(2*D)
    extra = np.where(reverse, 100*(q/D - (m-half(m, k))), 0.)
    if np.any(extra < -1e-10):
        raise ArithmeticError('A reversal has the wrong direction')
    return finite, reverse, p < D//20, extra


def metrics(scored, mask):
    f, rev, low, extra = (z[:, mask] for z in scored)
    with np.errstate(invalid='ignore'):
        diff = (rev & low).sum(1)/(f & low).sum(1) - (rev & ~low).sum(1)/(f & ~low).sum(1)
    # Additional sensitivity after seeing the scores. Drop the largest in
    # the actual panel and in each simulated panel, using the same draws.
    trimmed = (extra.sum(1)-extra.max(1))/(mask.sum()-1)
    return np.column_stack([extra.mean(1), (extra >= 1.-1e-10).sum(1), rev.sum(1), 100*diff, trimmed])


def main():
    for name, sig in [('cells.csv', 'c38720ecf74a56cc3fbed8303eb8d115294d2178c8db8231c15865073855f935'),
                      ('MAGNITUDE_PROTOCOL.md', '5ab0e9958598ba293ae56d7b8dc942c24e7c242cc3abba85b61c377cf211a613')]:
        if sha256((HERE/name).read_bytes()).hexdigest() != sig:
            raise ValueError(name)
    data = pd.read_csv(HERE/'cells.csv')
    check = pd.read_csv(HERE/'fit.csv').query("calibration == 'pooled'")
    order = ['survey', 'iso', 'year', 'q']
    rows, cases = [], []
    for i, prog in enumerate(['MICS', 'DHS']):
        sub = data.loc[data.survey == prog].sort_values(order)
        systems = sub.iso.unique()
        counts = sub.n.to_numpy(dtype=np.int64).reshape(-1, 2, 2, 2)
        observed = np.rint(sub.p.to_numpy()*10_000).astype(np.int64).reshape(counts.shape)
        group = observed.sum(3)/D
        fitted = np.array([constrained(pair) for pair in group])
        ref = check.loc[check.survey == prog].sort_values(order)
        np.testing.assert_array_equal(sub[order].values, ref[order].values)
        np.testing.assert_allclose(fitted, ref.latent.values.reshape(counts.shape).mean(3),
                                   rtol=0, atol=1e-10)
        probs = np.broadcast_to(fitted[..., None], counts.shape)
        samples = {prog: np.ones(len(systems), dtype=bool)}
        if i == 0:
            samples['outside'] = ~np.isin(systems, data.loc[data.survey == 'DHS', 'iso'])
        initial = score(observed[None, ...])
        targets = {label: metrics(initial, mask)[0] for label, mask in samples.items()}
        for j, iso in enumerate(systems):
            f, rev, low, extra = (v[0, j] for v in initial)
            p, r, q, s = group[j].ravel()
            expected = np.nan
            if f:
                # Cross-check the scoring formula by solving for the poorer rate directly.
                ratio = r*(1-p)/(p*(1-r))
                t = s+q
                expected = brentq(lambda v: (t-v)*(1-v)-ratio*v*(1-t+v),
                                  max(0., t-1), min(1., t), xtol=1e-14)
                np.testing.assert_allclose(extra, 100*(q-expected) if rev else 0., rtol=0, atol=1e-9)
            cases.append(dict(survey=prog, iso=iso, finite=f, reversal=rev, below5=low, poor0=p,
                              rich0=r, poor1=q, rich1=s, implied_poor1=expected, score_pp=extra))
        for divisor in [2, 1, 4]:
            base = (2*counts+divisor)//(2*divisor)
            chunks = {label: [] for label in samples}
            for block in range(50):
                rng = np.random.Generator(np.random.PCG64([290119, i, divisor, block]))
                x = rng.binomial(base, probs, size=(1000, *base.shape))
                # Exact rational rounding to four decimals (ties to even).
                scaled, rem = np.divmod(10_000*x, base)
                scaled += (rem*2 > base) | ((rem*2 == base) & (scaled%2 == 1))
                outcomes = score(scaled)
                for label, mask in samples.items():
                    chunks[label].append(metrics(outcomes, mask))
            for label, replicate in chunks.items():
                for name, target, sims in zip((*NAMES,'drop_max_pp'), targets[label], np.vstack(replicate).T):
                    valid = sims[np.isfinite(sims)]
                    n = len(valid)
                    hits = int((valid >= target-1e-10).sum())
                    tail = hits/n
                    limits = binomtest(hits, n).proportion_ci(.95, method='exact')
                    a, b = np.quantile(valid, [.025, .975])
                    rows.append(dict(sample=label, divisor=divisor, statistic=name,
                                     systems=samples[label].sum(), observed=target, mean=valid.mean(),
                                     q025=a, q975=b, valid=n, ge=hits, tail=tail,
                                     mcse=np.sqrt(tail*(1-tail)/n), exact_lo=limits.low, exact_hi=limits.high))
    for stat, path in [(False, 'magnitude.csv'), (True, 'posthoc.csv')]:
        frame = pd.DataFrame([r for r in rows if (r['statistic']=='drop_max_pp')==stat])
        print(frame.round(5).to_string(index=False))
        frame.to_csv(HERE/path, index=False)
    pd.DataFrame(cases).to_csv(HERE/'magnitude_cases.csv', index=False)


if __name__ == '__main__':
    main()
