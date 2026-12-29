"""Reconcile November UIS enrolment and teacher counts before scoring changes."""
import csv
import gzip
import hashlib
import io
import itertools
import math
import statistics
import sys
from collections import Counter, defaultdict
from pathlib import Path
from zipfile import ZipFile

sdg, opri, panel = map(Path, sys.argv[1:])
for path, expected in zip((sdg, opri, panel), (
        'cb74bb6a8d81f4aed1a173732545954a1ddd09008dbd55a4a14a4036723b0fea',
        'eac7b6f4ae6544974337d65e444330508b44ce94885b74364e59787be659bdac',
        'd86e033ea5b5a36e6328a14777f5a6376f562f03257e76d0997ec6ca7a6e359f')):
    if hashlib.sha256(path.read_bytes()).hexdigest() != expected:
        raise ValueError('Unexpected version of ' + path.name)
with gzip.open(panel, 'rt') as stream:
    regions = {r['code']: r['region'] for r in csv.DictReader(stream)}
assert len(regions) == 217
levels = ['primary', 'lower', 'upper']
labels = {}
for i, (level, suffix) in enumerate(zip(levels, ('62','64','70')), start=1):
    for v, code in zip('PTRS', ('200'+suffix,'201'+suffix,'PTRHC.'+str(i),'TRTP.'+str(i))):
        labels[code] = level, v
values, issues = {}, {}
sources = defaultdict(set)
other = set()
for path, release in ((sdg, 'SDG'), (opri, 'OPRI')):
    with ZipFile(path) as z:
        for table in ('DATA_NATIONAL','METADATA'):
            with z.open(f'{release}_{table}.csv') as stream:
                reader = csv.reader(io.TextIOWrapper(stream, encoding='utf-8-sig', newline=''), strict=True)
                hdr = next(reader)
                for entry in reader:
                    if not entry or entry[0] not in labels:
                        continue
                    assert len(entry) == len(hdr)
                    row = dict(zip(hdr, entry))
                    c = row['COUNTRY_ID']
                    t = int(row['YEAR'])
                    if c not in regions or t < 2000 or t > 2025:
                        continue
                    level, v = labels[row['INDICATOR_ID']]
                    k = level, c, t, v
                    if table == 'METADATA':
                        if row['TYPE'] == 'Source:Data sources':
                            sources[k].add(row['METADATA'].strip())
                        else:
                            other.add(k)
                        continue
                    assert k not in values and k not in issues
                    if row['MAGNITUDE'].strip() or row['QUALIFIER'].strip():
                        issues[k] = 'flag'
                    elif not row['VALUE'].strip():
                        issues[k] = 'missing'
                    else:
                        n = float(row['VALUE'])
                        if not math.isfinite(n) or n <= 0 or (v == 'S' and n > 100):
                            issues[k] = 'range'
                        else:
                            values[k] = n

def exclude(level, c, dates, variables):
    keys = [(level,c,t,v) for t in dates for v in variables]
    for k in keys:
        if k not in values:
            return issues.get(k, 'missing')
    if other.intersection(keys):
        return 'note'
    if any(len(sources[k]) != 1 or '' in sources[k] for k in keys):
        return 'unclear_source'
    if len(set.union(*(sources[k] for k in keys))) != 1:
        return 'different_source'
    for t in dates:
        p, a, r = (values[level,c,t,v] for v in 'PTR')
        if abs(p / a - r) > r * .0001:
            return 'counts'
    return ''

def sign(x, limit):
    return 'up' if x >= limit else ('down' if x <= -limit else 'small')

def write(name, rows):
    with open(name + '.csv', 'w', newline='') as f:
        out = csv.DictWriter(f, fieldnames=list(rows[0]), lineterminator='\n')
        out.writeheader()
        out.writerows(rows)

def systems(rows):
    return len({r['code'] for r in rows})

def expansion(r, k):
    return sign(r['P_pct'], k) == 'up' and sign(r['R_pct'], k) == 'down'

def stats(rows, k):
    subsets = defaultdict(list)
    for r in rows:
        subsets[r['code']].append(sign(r['S_pp'], k) == 'down')
    out = dict(periods=len(rows), systems=systems(rows))
    for d in ['down','small','up']:
        subset = [r for r in rows if sign(r['S_pp'], k) == d]
        out[d] = len(subset)
        out[d+'_systems'] = systems(subset)
    out['system_mean_down'] = statistics.mean(statistics.mean(g) for g in subsets.values()) if rows else ''
    return out

report, shifts, cells, coverage, checks = [], [], [], [], []
for level in levels:
    both = []
    for c in sorted(regions):
        for t in range(2000, 2023):
            dates = (t, t+3)
            record = dict(level=level, code=c, region=regions[c], start=t)
            reason = exclude(level, c, dates, 'PTR')
            if reason:
                report.append(dict(**record, gate='counts_'+reason, P='', R=''))
                continue
            reason = exclude(level,c,dates,'PTRS')
            data = {}
            for v in ('PTR' if reason else 'PTRS'):
                a, b = [values[level,c,y,v] for y in dates]
                data[v+'0'], data[v+'3'] = a, b
                if v == 'S':
                    data['S_pp'] = b - a
                else:
                    data[v+'_pct'] = 100 * (b - a) / a
            report.append(dict(**record, gate='share_'+reason if reason else 'eligible',
                               P=sign(data['P_pct'],2), R=sign(data['R_pct'],2)))
            if reason:
                continue
            full = not exclude(level,c,range(t,t+4),'PTRS')
            both.append(dict(**record, **data, complete_years=int(full),
                             source=next(iter(sources[level,c,t,'P']))))
    shifts.extend(both)
    # Bound unresolved changes after requiring only the pupil/teacher count gate.
    nregions = len({r['region'] for r in both})
    ok = systems(both) >= 30 and nregions >= 3
    print(level, 'reports', len(both), 'systems', systems(both), 'regions', nregions, 'gate', ok)
    if not ok:
        continue
    base = [r for r in both if expansion(r, 2)]
    reverse = [r for r in both if sign(r['P_pct'],2)=='up' and sign(r['R_pct'],2)=='up']
    lost = [r for r in report if r['level']==level and r['gate'].startswith('share_')
            and r['P']=='up' and r['R']=='down']
    den = len(base) + len(lost)
    hits = sum(r['S_pp'] <= -2 for r in base)
    coverage.append(dict(level=level, systems=systems(both), regions=nregions, periods=len(both),
                         expanding_with_ratio_down=den, eligible=len(base),
                         missing_or_unusable=len(lost),
                         missing_only=sum(r['gate']=='share_missing' for r in lost),
                         min_down=hits/den if den else '', max_down=(hits+len(lost))/den if den else ''))
    for p,r,s in itertools.product(('up','small','down'), repeat=3):
        sl = [u for u in both if sign(u['P_pct'],2)==p and sign(u['R_pct'],2)==r and sign(u['S_pp'],2)==s]
        cells.append(dict(level=level, pupils=p, pupils_per_teacher=r, professional_share=s,
                          periods=len(sl), systems=systems(sl)))
    assert sum(c['periods'] for c in cells if c['level']==level) == len(both)
    for name, group, k in [
            ('main', base, 2),
            ('larger_changes', [r for r in both if expansion(r,5)], 5),
            ('disjoint', [r for r in base if (r['start']-2000)%3==0], 2),
            ('before_2020', [r for r in base if r['start']+3 <= 2019], 2),
            ('complete', [r for r in base if r['complete_years']], 2),
            ('first', [next(g) for _,g in itertools.groupby(base, key=lambda r:r['code'])], 2),
            ('interior', [r for r in base if 2 <= r['S0'] <= 98], 2),
            ('ratio_up', reverse, 2)]:
        checks.append(dict(level=level, test=name, **stats(group,k)))
    print('main comparison',stats(base,2))
write('coverage', coverage)
write('checks', checks)
write('directions', cells)
write('periods', shifts)
write('eligibility', report)
