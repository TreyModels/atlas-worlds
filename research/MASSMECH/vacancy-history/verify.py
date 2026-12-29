"""Audit published aggregate estimates and reproduce the supplementary accounting."""
from pathlib import Path
from math import isclose, hypot
import hashlib, csv

base = Path(__file__).resolve().parent

def read(name):
    with (base / name).open(encoding='utf-8') as file:
        return list(csv.DictReader(file))

def close(x, y, tol=0.00001):
    assert isclose(x, y, abs_tol=tol), (x, y)

def verify():
    assert hashlib.sha256((base/'design.md').read_bytes()).hexdigest() == (base/'design.sha256').read_text().split()[0]
    rows = read('dhs.csv')
    data = {(r['year'], r['age'], r['measure'], r['group']): r for r in rows}
    assert len(data) == len(rows)
    for r in rows:
        assert float(r['lo']) <= float(r['pct_or_gap']) <= float(r['hi'])
        if r['unweighted_n_rounded']:
            assert float(r['unweighted_n_rounded']) >= 100 and float(r['miss_pct']) <= 15
    for row in read('differences.csv'):
        key = (row['age'], row['measure'], row['group'])
        a,b = (data[(row[y],)+key] for y in ('first','last'))
        delta = float(b['pct_or_gap'])-float(a['pct_or_gap'])
        width = 1.96*hypot(float(a['se']),float(b['se']))
        close(delta, float(row['change_pp']))
        close(delta-width,float(row['lo']))
        close(delta+width,float(row['hi']))
    for row in read('urban.csv'):
        close(float(row['total_pp']), float(row['within_pp'])+float(row['composition_pp']))
    # This secondary calculation follows inspection of the aggregate results.
    # H = S * R / 100 for three percentages. Average endpoints symmetrically.
    out=[]
    for age in ['25-34','30-39']:
        parts=[]
        for group in ['bottom40','top40','all']:
            def get(yr,measure):
                return float(data[yr,age,measure,group]['pct_or_gap'])
            (s0,r0,h0),(s1,r1,h1) = [
                [get(yr,k) for k in ['secondary_or_more','higher_if_secondary_or_more','higher']]
                for yr in ['1993','2022']]
            close(s0*r0/100,h0)
            close(s1*r1/100,h1)
            p=(s1-s0)*(r0+r1)/200
            q=(r1-r0)*(s0+s1)/200
            close(p+q,h1-h0)
            seq=[s0,s1,r0,r1,h0,h1,p,q,h1-h0]
            parts.append(seq)
            out.append([age,group]+seq)
        out.append([age,'top40 minus bottom40']+[high-low for low,high in zip(parts[0],parts[1])])
    with (base/'progression.csv').open('w') as f:
        writer=csv.writer(f,lineterminator='\n')
        writer.writerow(['age','group','secondary_1993','secondary_2022','conditional_1993','conditional_2022',
                         'higher_1993','higher_2022','secondary_component_pp','conditional_component_pp','total_change_pp'])
        for r in out:
            writer.writerow(r[:2]+[f'{x:.6f}' for x in r[2:]])
    for r in read('economy.csv'):
        if r['tax_pct']:
            close(float(r['implied_tax_pc']),float(r['tax_pct'])*float(r['income'])/100,.0001)
    for r in read('subic/comparison_totals.csv'):
        pairs=read('subic/'+r['comparison']+'_pairs.csv')
        assert int(r['pairs'])==len(pairs)
        assert int(r['eligible'])==sum(a['baseline'].startswith('eligible') for a in pairs)
        for outcome in ['unspecified_HS','vocational_or_college','no_general_floor','conflicting_post_minima','junior_mentioned','senior_or_K12_mentioned']:
            assert int(r[outcome])==sum(a['post_class']==outcome for a in pairs)
    print('Aggregate checks passed',len(rows),'estimates and contrasts,',len(read('differences.csv')),'changes.')

if __name__ == '__main__':
    verify()
