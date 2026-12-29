"""Select WIDE aggregate pairs. The sole input outside paper 01 is WIDE's published CSV."""
import sys
from pathlib import Path
from hashlib import sha256
import pandas as pd
import numpy as np

HERE = Path(__file__).resolve().parent
Q = (1, 2, 4, 5)
UP = 'comp_upsec_2029'
STAGES = ('comp_prim_1524', UP, 'comp_higher_2yrs_2529')


def verify(file, digest):
    if sha256(file.read_bytes()).hexdigest() != digest:
        raise ValueError(f"Source hash mismatch for {file.name}")


def prepare(wide, paper):
    verify(wide, '0743ca6887a7f4e2e70cb199b4e389e170257817bdca6635cd71c099b6e61798')
    verify(paper/'inputs/changes.csv', 'd5035ea647e3f08047e83dda29fefdfae0e5335c51f96308d02874973db33785')
    cols = ['survey','iso_code','year','wealth','category']+[c+s for c in STAGES for s in ('_m','_no')]
    raw = pd.read_csv(wide, encoding='latin1', low_memory=False, usecols=cols)
    cells = raw[raw.category.eq('Wealth') & raw.survey.isin(['MICS','DHS'])
                & raw.wealth.isin([f'Quintile {q}' for q in Q])].copy()
    assert cells.iso_code.notna().all() and (cells.year % 1 == 0).all()
    cells['q'] = cells.wealth.str[-1].astype(int)
    screen, eligible = [], []
    for (s, iso, y), group in cells.groupby(['survey','iso_code','year']):
        issues = ['discovery'] if iso == 'PHL' else []
        wave = []
        for c in STAGES if s == 'DHS' else [UP]:
            for q in Q:
                row = group.loc[(group.q == q) & group[c+'_m'].notna()]
                if len(row) != 1:
                    issues.append(f'{c}-Q{q}-estimates{len(row)}')
                    continue
                p, n = row[[c+'_m',c+'_no']].iloc[0]
                assert 0 <= p <= 1
                if not n >= 50:
                    issues.append(f'{c}-Q{q}-base')
                elif c == UP:
                    assert n == int(n)
                    wave.append(dict(survey=s,iso=iso,year=int(y),q=q,p=p,n=int(n)))
        screen.append(dict(survey=s,iso=iso,year=int(y),screen='|'.join(issues) or 'eligible'))
        if not issues:
            eligible.extend(wave)
    full = pd.DataFrame(eligible)
    dates = full.groupby(['survey','iso']).year
    pairs = full[((full.year == dates.transform('min')) | (full.year == dates.transform('max')))
                 & (dates.transform('nunique') >= 2)].copy()
    labels = pd.DataFrame(screen)
    labels = labels.merge(pairs[['survey','iso','year']].drop_duplicates().assign(selected=True),
                          how='left', on=['survey','iso','year'])
    labels.selected = labels.selected.eq(True)
    for s in ['MICS','DHS']:
        d = pairs[pairs.survey == s]
        assert len(d) == (29 if s == 'MICS' else 33)*8
        if s == 'DHS':
            prior = pd.read_csv(paper/'inputs/changes.csv').query('stage == "secondary"').set_index('iso3')
            reference = prior[['bottom0','top0','bottom1','top1']].sort_index()/100
        else:
            prior = pd.read_csv(paper/'results/predictions.csv').query('variant == "secondary"').set_index('iso')
            reference = prior[['p0','r0','p1','r1']].sort_index()
        assert sorted(prior.index) == sorted(d.iso.unique())
        np.testing.assert_array_equal(d.groupby('iso').year.agg(['min','max']).values,
                                      prior[['start','end']].sort_index().values)
        np.testing.assert_allclose(d.p.values.reshape(-1,4,2).mean(2), reference.values, atol=1e-12, rtol=0)
        print(s, len(d)//8, 'matched pairs, minimum base', d.n.min())
    labels.to_csv(HERE/'selection.csv', index=False)
    pairs.to_csv(HERE/'cells.csv', index=False)


if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError('Enable assertions for input checks')
    prepare(Path(sys.argv[1]), Path(sys.argv[2]) if len(sys.argv)>2 else HERE.parent)
