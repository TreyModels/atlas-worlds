"""Compare three readings of the same education disbursement total, in dollars."""
import csv
import hashlib
import itertools
import statistics
from collections import defaultdict
from pathlib import Path

def save(name, rows):
    with open(name+'.csv','w',newline='') as f:
        w = csv.DictWriter(f,fieldnames=list(rows[0]),lineterminator='\n')
        w.writeheader()
        w.writerows(rows)

def sign(x, tolerance):
    if x == 0:
        return 'flat'
    if abs(x) <= tolerance:
        return 'near'
    return 'up' if x > 0 else 'down'

def substantial(x, base):
    return abs(x) >= 100_000 and abs(x)*20 >= base

def count_countries(group):
    return len({u['code'] for u in group})

def profile(rows, test, col, direction, large=False):
    reverse = {'up':'down','down':'up'}[direction]
    base = [u for u in rows if u['total']==direction and
            (not large or substantial(u['dT'],u['T0']))]
    matched = [u for u in base if u['reason']=='ok']
    cases = [u for u in matched if u[col]==reverse and
             (not large or substantial(u['dB'],u['T0']))]
    ids = {(r['code'],r['start']) for r in cases}
    by_system = defaultdict(list)
    for r in matched:
        by_system[r['code']].append(int((r['code'],r['start']) in ids))
    n, m, k = len(base), len(matched), len(cases)
    return dict(test=test,total=direction,all_T=n,eligible=m,unresolved=n-m,
                systems=count_countries(matched),opposite=k,
                opposite_systems=count_countries(cases),
                fraction=k/m if m else '',
                mean_system_fraction=statistics.mean(statistics.mean(b) for b in by_system.values()) if m else '',
                lower=k/n if n else '',upper=(k+n-m)/n if n else '')

p = Path('national.csv')
if hashlib.sha256(p.read_bytes()).hexdigest() != 'ad02804ad2c1a4aab8f5a573975f3c9b6b1576dba419613ae62888ec916008f9':
    raise ValueError('Unexpected version of national.csv')
values = {}
with p.open(newline='') as f:
    for r in csv.DictReader(f):
        k = r['code'],int(r['year']),r['modality']
        assert k not in values
        values[k] = (int(r['usd_2024']) if r['usd_2024'] else None, r['status'])
frame = sorted({k[0] for k in values})

def check(c, y, m):
    v,status = values.get((c,y,m),(None,None))
    if v is None:
        return 'missing_'+m
    if status != 'A':
        return 'flag_'+m
    if m=='_T' and v<=0:
        return 'nonpositive_total'
    if v<0:
        return 'negative_'+m
    return ''

def amount(c, y, m):
    return values.get((c,y,m),('',None))[0]

def period(c, y, gap):
    dates = y, y+gap
    errors = [check(c,t,m) for m in ['_T','E01','E02'] for t in dates]
    for t in dates:
        if not any(check(c,t,m) for m in ['_T','E01','E02']):
            if amount(c,t,'E01')+amount(c,t,'E02') > amount(c,t,'_T'):
                errors.append('components_exceed_total')
    row = dict(code=c,start=y,end=dates[1],reason=next((e for e in errors if e),'ok'))
    for m,label in [('_T','T'),('E01','award'),('E02','imputed')]:
        row[label+'0'],row[label+'1'] = (amount(c,t,m) for t in dates)
    row.update(dT='',dE01='',dE02='',dB='',total='',balance='',minus_E01='',minus_E02='')
    if any(errors[:2]):
        return row
    dt = row['T1']-row['T0']
    row.update(dT=dt,total=sign(dt,1))
    if any(errors):
        return row
    d1, d2 = row['award1']-row['award0'], row['imputed1']-row['imputed0']
    db = dt-d1-d2
    assert db == (row['T1']-row['award1']-row['imputed1'])-(row['T0']-row['award0']-row['imputed0'])
    row.update(dE01=d1,dE02=d2,dB=db,balance=sign(db,3),
               minus_E01=sign(dt-d1,2),minus_E02=sign(dt-d2,2))
    return row

assert [sign(x,3) for x in [4,3,0,-2,-4]] == ['up','near','flat','near','down']
assert substantial(-100_000,2_000_000) and not substantial(-100_000,2_000_001)
pairs = {g:[period(c,y,g) for c in frame for y in range(2010,2026-g)] for g in [3,1]}
save('pairs',pairs[3]+pairs[1])
summaries, matrix, audit = [], [], []
for gap, rows in pairs.items():
    for reason in sorted({u['reason'] for u in rows}):
        cases = [u for u in rows if u['reason']==reason]
        audit.append(dict(gap=gap,reason=reason,periods=len(cases),systems=count_countries(cases)))
    for a,b in itertools.product(('up','flat','near','down'),repeat=2):
        cases = [u for u in rows if u['total']==a and u['balance']==b]
        matrix.append(dict(gap=gap,total=a,balance=b,periods=len(cases),systems=count_countries(cases)))
    assert sum(m['periods'] for m in matrix if m['gap']==gap)==sum(u['reason']=='ok' for u in rows)

main = pairs[3]
for test, group, col in [
    ('main',main,'balance'),
    ('omit_imputed_only',main,'minus_E02'),
    ('omit_awards_only',main,'minus_E01'),
    ('disjoint',[r for r in main if (r['start']-2010)%4==0],'balance'),
    ('through_2019',[r for r in main if r['end']<=2019],'balance'),
    ('from_2020',[r for r in main if r['start']>=2020],'balance'),
    ('one_year',pairs[1],'balance'),
    ('substantial',main,'balance')]:
    for d in ('up','down'):
        summaries.append(profile(group,test,col,d,test=='substantial'))
save('results',summaries)
save('directions',matrix)
save('audit',audit)
for d in ['up','down']:
    first = next((r for r in main if r['total']==d and r['balance'] in ('up','down')
                  and r['balance']!=d and substantial(r['dT'],r['T0']) and substantial(r['dB'],r['T0'])),None)
    print('First substantial example',d,first)
