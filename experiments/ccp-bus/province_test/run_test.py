"""Pre-registered provincial test (see PREREG.md). Land data: 粤开证券 (Luo Zhiheng) 2026-04-07, charts 6, 9, 10,
transcribed by hand from the chart images; 亿元."""
from pathlib import Path
import numpy as np
import pandas as pd
H = Path(__file__).resolve().parent
D = H.parent / 'sna_ccporg' / 'data'
land = pd.read_csv(H / 'land_revenue.csv').set_index('province')
assert len(land) == 31


def norm(x):
    if not isinstance(x, str):
        return None
    for p in land.index:
        if x.startswith(p):
            return p
    return None


n = pd.read_csv(D / 'nodes.csv', low_memory=False)
e = pd.read_csv(D / 'events_ledger.csv')
n['p'] = n.province.map(norm)
e['p'] = e.region.map(norm)
inv = e[(e.type == '被查') & e.p.notna()]
d = pd.DataFrame(index=land.index)
d['people'] = n.groupby('p').id.nunique()
d['investigated'] = inv.groupby('p').pid.nunique()
d['senior'] = inv[inv['rank'].isin(['副國', '正部', '副部'])].groupby('p').pid.nunique()
d = d.fillna(0)
d['rate'] = d.investigated / d.people
d['senior_rate'] = d.senior / d.people
d['fall_2124'] = 1 - land.y2024 / land.y2021
d['fall_2125'] = 1 - land.y2025 / land.y2021
d.to_csv(H / 'province_table.csv')


def spearman(a, b):
    return float(np.corrcoef(a.rank(), b.rank())[0, 1])


def test(sub, x, y, B=10000):
    rng = np.random.default_rng(20261208)
    rho = spearman(sub[x], sub[y])
    null = np.array([spearman(sub[x], pd.Series(rng.permutation(sub[y].to_numpy()), index=sub.index)) for _ in range(B)])
    return rho, float((1 + (null >= rho).sum()) / (B + 1))


print('investigations matched to a province:', len(inv), 'of', int((e.type == '被查').sum()))
rho, p = test(d, 'fall_2124', 'rate')
print(f'PRIMARY  2021-24 fall vs investigation rate, 31 provinces: rho={rho:+.3f}  one-sided p={p:.3f}')
munis = ['北京', '上海', '天津', '重庆', '西藏']
for label, sub, x, y in [('2021-25 fall, 27 provinces', d.dropna(subset=['fall_2125']), 'fall_2125', 'rate'),
                         ('senior ranks only', d, 'fall_2124', 'senior_rate'),
                         ('without municipalities and Tibet', d.drop(munis), 'fall_2124', 'rate'),
                         ('raw count of investigated', d, 'fall_2124', 'investigated')]:
    rho, p = test(sub, x, y)
    print(f'secondary {label:34s} rho={rho:+.3f}  p={p:.3f}')
res = d[['investigated', 'people']].copy()
lx = np.log(d.people.clip(lower=1)); X = np.column_stack([np.ones(len(d)), lx])
d['resid'] = np.log1p(d.investigated) - X @ np.linalg.lstsq(X, np.log1p(d.investigated), rcond=None)[0]
rho, p = test(d, 'fall_2124', 'resid')
print(f'secondary count controlling for log people          rho={rho:+.3f}  p={p:.3f}')
print('\ncoverage check: land fall vs people listed rho =', round(spearman(d.fall_2124, d.people), 2))
print(d.sort_values('fall_2124', ascending=False)[['fall_2124', 'investigated', 'people', 'rate']].round(3).to_string())
