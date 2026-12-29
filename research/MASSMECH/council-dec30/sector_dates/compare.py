"""python3 -B compare.py source_directory. Only public national estimates."""
from pathlib import Path
from itertools import combinations, product
from math import log, fsum
from statistics import mean
from collections import Counter
import csv
import sys

from support import read

KEYS = {'e': 'EMP', 'q': 'VA_Q05', 'v': 'VA'}
YEARS = tuple(range(1975, 2006, 5))
labels = ['e', 'q', 'v']
df, panel = read(Path(sys.argv[1]))
df.Country = df.Country.replace({'MOR': 'MAR'})
codes = sorted(df.Country.unique())
df = df[df.Variable.isin(KEYS.values()) & df.Year.isin(YEARS)]
schools = {(i, y): s for i, y, s in panel.itertuples(index=False, name=None)}
sector = {(r.Country, r.Year, r.Variable): r for r in df.itertuples()}
def write(file, rows):
    with open(file + '.csv', 'w', newline='', encoding='utf8') as f:
        writer = csv.DictWriter(f, fieldnames=list(rows[0]), lineterminator='\n')
        writer.writeheader()
        writer.writerows(rows)

def missing(r):
    return r is None or not (0 < r.AGR < r.SUM)

coverage, years, windows, residuals = [], [], [], []
for code in codes:
    absent = dict(school=sum((code, y) not in schools for y in YEARS))
    for k, field in KEYS.items():
        absent[k] = sum(missing(sector.get((code, y, field))) for y in YEARS)
    coverage.append(dict(code=code, included=int(not any(absent.values())), **absent))
    if any(absent.values()):
        continue
    annual = {}
    for year in YEARS:
        annual[year] = row = dict(code=code, year=year, school=schools[code, year])
        for k, field in KEYS.items():
            r = sector[code, year, field]
            parts = [getattr(r, j) for j in 'AGR MIN MAN PU CON WRT TRA FIRE GOV OTH'.split()]
            # GGDC combines two service categories in some series.
            assert all(x == x for x in parts[:8]) and any(x == x for x in parts[-2:])
            res = abs(fsum(x for x in parts if x == x) - r.SUM) / r.SUM
            assert res <= 1e-8
            residuals.append(res)
            row[k] = 100 * (1 - r.AGR / r.SUM)
            row[k + '_ratio'] = (r.SUM - r.AGR) / r.AGR
        years.append(row)
    for y in YEARS[:-2]:
        s, t = annual[y], annual[y + 10]
        ds = t['school'] - s['school']
        z = dict(code=code, start=y, end=y+10, school0=s['school'], dschool=ds,
                 large=int(ds >= 1), room=int(all(s[k] <= 97 for k in labels)))
        for k in labels:
            z[k+'0'] = s[k]
            z['d'+k] = t[k] - s[k]
            z['hit_'+k] = int(z['d'+k] >= 3)
            z['dlog_'+k] = log(t[k+'_ratio']/s[k+'_ratio'])
        def delta_ratio(a,b):
            return log((t[a+'_ratio']/t[b+'_ratio'])/(s[a+'_ratio']/s[b+'_ratio']))
        z['productivity'] = delta_ratio('q','e')
        z['valuation'] = delta_ratio('v','q')
        assert abs(z['dlog_q'] - z['dlog_e'] - z['productivity']) < 1e-10
        assert abs(z['dlog_v'] - z['dlog_q'] - z['valuation']) < 1e-10
        z['eqv'] = ''.join(str(z['hit_'+k]) for k in labels)
        windows.append(z)
assert len(years) == 34*7 and len(windows) == 34*5
print('Max fractional sector sum error %.3g over %d totals.'%(max(residuals),len(residuals)))
write('coverage',coverage)
write('levels',years)
write('windows',windows)

def pair(r, a, b):
    x, y = r['d'+a], r['d'+b]
    return (int(x >= 3), int(y >= 3), x*y < 0, x*y < 0 and min(abs(x), abs(y)) >= 1)

def describe(rows, a, b):
    code = sorted({r['code'] for r in rows})
    events = [(r['code'], *pair(r,a,b)) for r in rows]
    counts = Counter((i, j) for c,i,j,u,v in events)
    discord = Counter(c for c,i,j,u,v in events if i != j)
    n = len(rows)
    totals = Counter(c for c,i,j,u,v in events)
    n_d = sum(discord.values())
    out = [(n_d - discord[c]) / (n-totals[c]) for c in code if totals[c] < n]
    return dict(n=n, systems=len(code), both=counts[1,1], first_only=counts[1,0],
        second_only=counts[0,1], neither=counts[0,0], different=n_d,
        systems_different=len(discord), opposite=sum(u for c,i,j,u,v in events),
        systems_opposite=len({c for c,i,j,u,v in events if u}),
        opposite_ge1=sum(v for c,i,j,u,v in events),
        systems_opposite_ge1=len({c for c,i,j,u,v in events if v}),
        fraction=n_d/n if n else None,
        equal_systems=mean(discord[c]/totals[c] for c in code) if code else None,
        omit_low=min(out,default=None),omit_high=max(out,default=None))

summaries, reverse, systems = [], [], []
for l in [1,0]:
    for c in sorted({r['code'] for r in windows}):
        sub=[r for r in windows if r['code']==c and r['large']==l]
        systems.append(dict(code=c,large=l,**describe(sub,'e','q')))
for view, filt in [('all',lambda r:True),('room',lambda r:r['room']),
                   ('alternate',lambda r:r['start'] in (1975,1985,1995))]:
    base=[r for r in windows if filt(r)]
    for l in [1,0]:
        sample=[r for r in base if r['large']==l]
        for a,b in combinations(labels,2):
            d=describe(sample,a,b)
            summaries.append(dict(view=view,large=l,pair=a+b,**d))
            print(view,l,a+b,*(d[k] for k in ('n','systems','both','first_only','second_only',
                'neither','systems_different','opposite','opposite_ge1')))
    for bits in product('01', repeat=3):
        key=''.join(bits)
        sample=[r for r in base if r['eqv']==key]
        n=len(sample)
        n_large=sum(r['large'] for r in sample)
        reverse.append(dict(view=view,eqv=key,windows=n,systems=len({r['code'] for r in sample}),
                            large=n_large,other=n-n_large,large_fraction=n_large/n if n else None))
write('comparisons',summaries)
write('by_system',systems)
write('schooling_by_pattern',reverse)
