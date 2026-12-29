"""Fit latent group and quintile probabilities without any random generation."""
import numpy as np
import pandas as pd
from scipy.special import expit, logit
from scipy.optimize import brentq
from prepare import HERE, verify


def split(avg, delta):
    """Find a pair with target arithmetic mean and logit difference delta."""
    if avg == 0:
        return np.zeros(2)
    z = np.array([0., delta])
    root = brentq(lambda x: expit(x + z).mean() - avg, -80, 80, xtol=1e-14)
    return expit(root + z)


def calibrate(d, method):
    p = d.p.to_numpy().reshape(2, 2, 2)  # date, pair, quintile
    n = d.n.to_numpy().reshape(p.shape)
    y = p.mean(2)
    means = y.mean(1)
    # Across-date smoothing applies only to the pair of nuisance contrasts.
    pooled = ((p*n).sum(0) + 0.5)/(n.sum(0) + 1)
    contrast = np.diff(logit(pooled), axis=1).ravel()

    def by_date(b):
        return np.stack([split(m, b) for m in means])

    if method == 'first' and np.all((0 < y[0]) & (y[0] < 1)):
        b = logit(y[0,1]) - logit(y[0,0])
    else:
        b = brentq(lambda t: by_date(t)[:,1].sum() - y[:,1].sum(), -32, 32, xtol=1e-14)
    f = by_date(b)
    fitted = np.array([[split(a, c) for a, c in zip(row, contrast)] for row in f])
    z = fitted.mean(2)
    np.testing.assert_allclose(z, f, rtol=0, atol=1e-12)
    np.testing.assert_allclose(z.mean(1), means, rtol=0, atol=1e-12)
    if method == 'pooled':
        np.testing.assert_allclose(z.sum(0), y.sum(0), rtol=0, atol=1e-12)
    else:
        np.testing.assert_allclose(z[0], y[0], rtol=0, atol=1e-12) if y[0,0] else None
    rows = []
    for i,year in enumerate(d.year.unique()):
        if means[i] > 0:
            assert np.all((0 < fitted[i]) & (fitted[i] < 1))
            assert abs(logit(z[i,1]) - logit(z[i,0]) - b) < 1e-9
            np.testing.assert_allclose(np.diff(logit(fitted[i]), axis=1).ravel(), contrast, rtol=0, atol=1e-9)
        else:
            assert d.survey.iat[0] == 'MICS' and d.iso.iat[0] == 'NPL' and year == 2025
        rows.append(dict(calibration=method,survey=d.survey.iat[0],iso=d.iso.iat[0],year=year,
                         observed_poor=y[i,0],observed_rich=y[i,1],fitted_poor=z[i,0],fitted_rich=z[i,1],
                         observed_mean=means[i],fitted_mean=z[i].mean(),common_log_or=b,
                         finite_fit=bool(means[i])))
    return d.assign(calibration=method, latent=fitted.ravel()), rows


def fit():
    verify(HERE/'cells.csv','c38720ecf74a56cc3fbed8303eb8d115294d2178c8db8231c15865073855f935')
    d = pd.read_csv(HERE/'cells.csv')
    frames, margins = [], []
    for method in ['pooled','first']:
        for _,sub in d.groupby(['survey','iso']):
            out, checks = calibrate(sub, method)
            frames.append(out)
            margins.extend(checks)
    fitted = pd.concat(frames, ignore_index=True)
    fitted.to_csv(HERE/'fit.csv', index=False)
    pd.DataFrame(margins).to_csv(HERE/'margins.csv', index=False)
    return fitted


if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError('Enable assertions for fit checks')
    fit()
