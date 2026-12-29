"""Unplanned robustness check. Score sizes on the exact panels in the main experiment."""
import simulate as s
from magnitude import score, HERE
from scipy.special import ndtr
from scipy.stats import binomtest
import pandas as pd
import numpy as np


def compare():
    raw = pd.read_csv(HERE/'fit.csv', float_precision='round_trip')
    actual = pd.read_csv(HERE/'magnitude_cases.csv')
    original = pd.read_csv(HERE/'joint.csv')
    output = []
    for i,(scenario, div, method, sign) in enumerate(s.SCENARIOS):
        for j, survey in enumerate(['MICS', 'DHS']):
            d = raw.loc[(raw.survey == survey) & (raw.calibration == method)]
            names = d.iso.unique()
            obs = actual[actual.survey == survey].set_index('iso').loc[names]
            probs = d.latent.to_numpy().reshape(len(names), 2, 4)
            n = (d.n.to_numpy().reshape(probs.shape)+div//2)//div
            tables = s.cdf_tables(n, probs) if sign else []
            draws = []
            for b in range(s.BLOCKS):
                rng = np.random.Generator(np.random.PCG64([291201,i,b,j]))
                shape = (s.SIZE, *probs.shape)
                if sign:
                    common = rng.standard_normal((*shape[:-1],1))
                    u = ndtr(np.sqrt(.3)*common*[1,1,sign,sign]+np.sqrt(.7)*rng.standard_normal(shape))
                    k = np.stack([np.searchsorted(table,uu) for table, uu
                                  in zip(tables,u.reshape(s.SIZE,-1).T)], axis=1).reshape(shape)
                else:
                    k = rng.binomial(n, probs, size=shape)
                ticks = s.published(k,n).reshape(s.SIZE,len(names),2,2,2)
                draws.append(score(ticks))
            masks = {survey: np.ones(len(names),dtype=bool)}
            if not j:
                masks['outside'] = ~np.isin(names,actual.loc[actual.survey=='DHS','iso'])
            for sample, mask in masks.items():
                f, rev, low, val = [np.vstack(x)[:,mask] for x in zip(*draws)]
                simulated = pd.DataFrame(dict(low=low.sum(1),finite_low=(f&low).sum(1),
                    finite_high=(f&~low).sum(1),reversal_low=(rev&low).sum(1),reversal_high=(rev&~low).sum(1)))
                # Validate every denominator and reversal count against the saved joint distribution.
                sel = (original.scenario==scenario)&(original['sample']==sample)
                tab = original[sel].set_index(list(simulated.columns)).frequency.sort_index()
                pd.testing.assert_series_equal(simulated.value_counts().sort_index(),tab,check_names=False)
                def statistics(v):
                    return dict(mean_excess_pp=v.mean(1), at_least_1pp=(v>=1.-1e-10).sum(1),
                                drop_max_pp=(v.sum(1)-v.max(1))/(v.shape[1]-1))
                point = statistics(obs.score_pp.values[mask][None,:])
                for name, v in statistics(val).items():
                    target = point[name][0]
                    hits = int(np.sum(v>=target-1e-10))
                    ci = binomtest(hits,len(v)).proportion_ci(.95,method='exact')
                    output.append(dict(scenario=scenario, sample=sample, statistic=name,
                        observed=target, mean=v.mean(), q025=np.quantile(v,.025), q975=np.quantile(v,.975),
                        ge=hits, draws=len(v), tail=hits/len(v), exact_lo=ci.low,exact_hi=ci.high))
    df = pd.DataFrame(output)
    df.to_csv(HERE/'replay_sizes.csv', index=False)
    print('All 18 joint distributions matched. MICS checks')
    print(df[df['sample']=='MICS'].round(6).to_string(index=False))


if __name__ == '__main__':
    compare()
