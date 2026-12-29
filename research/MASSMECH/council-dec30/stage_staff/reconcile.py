"""Compare the separate extractions, all signs and the resampling summaries."""
from pathlib import Path
import csv,re
from decimal import Decimal
from fractions import Fraction
d=Path(__file__).resolve().parent
lines=(d/'check.txt').read_text().splitlines()
def one(prefix):
    result=[s for s in lines if s.startswith(prefix)]
    assert len(result)==1
    return result[0]
detail=lines[lines.index(one('Detail:'))+1:]
with (d/'directions.csv').open() as f:
    records=list(csv.DictReader(f))
assert len(detail)==len(records)
def sign(x):return (x>0)-(x<0)
for r,s in zip(records,detail):
    assert s.split()[0]==r['code']
    expected=[int(r[k]) for k in ('t','pupil_sign','age_sign')]
    for name in ['prior','concurrent','later']:
        expected.extend(sign(Decimal(r[name+'_'+k+'_change'])) for k in ('lower','upper'))
        expected.extend(int(r[name+'_'+k]) for k in ('sign','match'))
    assert expected==list(map(int,re.findall(r'-?\d+',s[3:]))),s
main=one('main exact').split()
limits=one('19999 whole-system').split()
_,panel,omits=(d/'interval.txt').read_text().splitlines()
actual=panel.split()[-3:]+omits.split()[-2:]
expected=[float(Fraction(main[2])),*map(float,limits[-2:]+main[-2:])]
assert all(abs(float(a)-b)<1e-9 for a,b in zip(actual,expected))
print('Matched all',len(detail),'histories, contrast, bootstrap interval and omission limits.')
