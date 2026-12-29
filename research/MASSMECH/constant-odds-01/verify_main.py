"""Independent checks of strict signs, integer rounding and inclusive simulation tails."""
from fractions import Fraction as F
from simulate import HERE, published, classify
import numpy as np
import pandas as pd


def audit():
    # Exhaust every numerator for selected bases including exact half-ties.
    for n in (38, 75, 150, 320, 640, 1024, 2649, 7649):
        k = np.arange(n+1,dtype=np.int64)
        a = [round(F(i*10000,n)) for i in range(n+1)]
        np.testing.assert_array_equal(published(k,n),a)
    # Include a strict widening with identical OR=6 at both dates,
    # a tie on point gaps, zeros and the split exactly at .05.
    cases = [[1000,4000,2000,6000], [500,2500,4000,6000], [0,4000,5000,7500],
             [0,0,2500,3000], [500,2500,1500,10000], [0,5000,1000,2500],
             [499,4000,1500,5500], [500,4000,1500,5500]]
    ticks = np.repeat(np.array(cases,dtype=np.int64),2,axis=1).reshape(1,-1,2,4)
    got = classify(ticks)
    for i, row in enumerate(cases):
        p, r, u, v = (F(k,10000) for k in row)
        valid = 0 < min(row) and max(row) < 10000
        odds = lambda x: x/(1-x)
        down = valid and odds(v)/odds(u) < odds(r)/odds(p)
        expected = dict(low=p<F(1,20),finite=valid,wider=v-u>r-p,odds_down=down,
                        reversal=down and v-u>r-p)
        for k, a in expected.items():
            assert bool(got[k][0,i]) == a
    ref = {'MICS':(F(7,11)-F(1,17),7,8), 'outside':(F(5,7)-F(1,16),5,6),
           'DHS':(F(19,23),19,19)}
    joint = pd.read_csv(HERE/'joint.csv')
    summary = pd.read_csv(HERE/'summary.csv')
    blocks = pd.read_csv(HERE/'blocks.csv')
    countries = pd.read_csv(HERE/'country.csv')
    old = set(countries.loc[countries.survey.eq('DHS'),'iso'])
    assert len(old) == 33 and len(countries) == 6*62
    assert summary.undefined.sum() == 0 and len(joint.groupby(['scenario','sample'])) == 18
    for (scenario,sample), sub in joint.groupby(['scenario','sample']):
        target = ref[sample]
        assert sub.frequency.sum() == 40000
        reconstructed = [F(r.reversal_low,r.finite_low)-F(r.reversal_high,r.finite_high)
                         for r in sub.itertuples()]
        assert reconstructed == [F(r.numerator,r.denominator) for r in sub.itertuples()]
        totals = sub.reversal_low + sub.reversal_high
        keep = lambda a: a[(a.scenario == scenario) & (a['sample'] == sample)]
        stats = keep(summary).set_index('stat')
        for k,obs,x in zip(['difference','reversal_low','reversal'],target,
                           [reconstructed,sub.reversal_low,totals]):
            inclusive = sum(int(f) for f,v in zip(sub.frequency,x) if v>=obs)
            ties = sum(int(f) for f,v in zip(sub.frequency,x) if v==obs)
            assert inclusive == stats.loc[k,'hits'] == keep(blocks).groupby('stat').hits.sum()[k]
            if k == 'difference':
                print(scenario,sample,'strict',inclusive-ties,'tied',ties,'inclusive',inclusive)
        subset = countries[(countries.scenario == scenario) &
                           (countries.survey == ('DHS' if sample == 'DHS' else 'MICS'))]
        if sample == 'outside':
            subset = subset[~subset.iso.isin(old)]
        for col in [col for col in subset if col.startswith('p_')]:
            np.testing.assert_allclose(subset[col].sum(),stats.loc[col[2:],'mean'],atol=1e-11,rtol=0)
    print('Main simulation checks passed.')


if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError('Enable assertions')
    audit()
