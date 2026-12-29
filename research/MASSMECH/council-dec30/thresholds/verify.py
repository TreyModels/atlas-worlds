"""Verify all six contrasts under all three reported rounding scenarios."""
from pathlib import Path
import csv, math
root=Path(__file__).resolve().parent
def read(name):
    with (root/name).open(newline='') as f:
        return list(csv.DictReader(f))
main={(r['scenario'],r['key']):r for r in read('results.csv') if r['holm6']}
check={(r['rounding'].replace('towards','toward'),r['key']):r for r in read('check.csv')}
assert main.keys()==check.keys() and len(main)==18
for k,r in main.items():
    for x,y in [('estimate','estimate_pp'),('se','se_pp'),('p2','p_two_sided'),('holm6','closed_bonferroni'),
                ('passes','reject05'),('lo95','lower95_pp'),('hi95','upper95_pp')]:
        assert math.isclose(float(r[x]),float(check[k][y]),rel_tol=1e-12,abs_tol=5.1e-8 if '95' in x else 0), (k,x)
print('Verified 18 comparisons of two calculations.')
