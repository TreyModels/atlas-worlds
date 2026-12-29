"""Verify published UNICEF profile coding from two independent reader files.
Run python3 independent.py [registration_costs_folder]. No network or personal records.
Checks consistency of coding and arithmetic, not the underlying legal statements.
"""
from collections import Counter
import csv
from hashlib import sha256
from pathlib import Path
import sys

root = Path(sys.argv[1]) if len(sys.argv)>1 else Path.cwd()
def read(name):
    with (root / (name+'.csv')).open(encoding='utf-8-sig',newline='') as f:
        return list(csv.DictReader(f))

assert sha256((root/'directory.csv').read_bytes()).hexdigest() == 'bcfbcb607a2074511bf0fac417bb410ad7fede57ce31f9154778a329b37714f7'
names = [r['directory_name'] for r in read('directory')]
assert len(names)==len(set(names))==46
left,right=read('reader1'),read('reader2')
for rows in (left,right):
    assert [r['directory_name'] for r in rows]==names
fields='access education scope registration certificate late substitute'.split()
resolutions={}
for r in read('decisions'):
    key=r['directory_name'], r['field']
    assert key not in resolutions and r['reason'].strip()
    resolutions[key]=r['decision']
expected={}
merged={}
different=set()
for f in fields:
    pairs=Counter((x[f],y[f]) for x,y in zip(left,right))
    assert all(a and b for a,b in pairs)
    stats=[sum(n for (a,b),n in pairs.items() if pred(a,b)) for pred in (
        lambda a,b: True, lambda a,b:a==b, lambda a,b:'unknown' not in (a,b),
        lambda a,b:a==b and a!='unknown')]
    expected[f]=stats
    print('Field, total, equal, both known, equal known:',f,*stats)
for country,x,y in zip(names,left,right):
    row={}
    for f in fields:
        if x[f]==y[f]:
            row[f]=x[f]
        else:
            different.add((country,f))
            row[f]=resolutions[country,f]
            assert row[f] in (x[f],y[f])
    row['comparison'] = row['certificate'] if (row['education'],row['registration'])==('listed','free') else 'outside'
    merged[country]=row
assert set(resolutions)==different
print('Resolved differences:',len(different))
def table(exclude=()):
    return Counter((v['education'],v['registration'],v['certificate']) for k,v in merged.items() if k not in exclude)
def focal(exclude=()):
    return Counter({c:n for (a,b,c),n in table(exclude).items() if (a,b)==('listed','free')})
for k,v in sorted(table().items()):
    print(*k, v)
for excl in [(),('SOMALIA','SUDAN')]:
    counts=focal(excl)
    print('Excluded:',excl,'Eligible:',sum(counts.values()),dict(sorted(counts.items())))
for cert in ('first_charge','general_charge','free','mixed','unknown'):
    print(cert,[k for k,r in merged.items() if r['comparison']==cert])
# Only now compare with the files produced by the primary analysis.
published=read('agreement')
assert len(published)==len(fields)
assert expected=={r['field']:[int(r[k]) for k in ('total','agreed','both_coded','agree_both_coded')] for r in published}
profiles=read('profiles')
assert [r['directory_name'] for r in profiles]==names
for r in profiles:
    key=r['directory_name']
    assert merged[key]=={f:r[f] for f in fields+['comparison']},key
text=(root/'summary.txt').read_text(encoding='utf-8').splitlines()
for i,select in enumerate((lambda r:True,lambda r:r['education']=='listed',lambda r:r['comparison']!='outside')):
    subset=[r for r in merged.values() if select(r)]
    offset=i*(len(fields)+1)
    assert int(text[offset].split()[-1])==len(subset)
    for j,f in enumerate(fields,1):
        col,entries=text[offset+j].strip().split(' ',1)
        assert col==f
        actual={p.split('=')[0]:int(p.split('=')[1]) for p in entries.split(', ')}
        assert actual==Counter(x[f] for x in subset),(i,f)
for cert in ('first_charge','general_charge','free','mixed','unknown'):
    row=next(x for x in text if x.startswith(cert+' '))
    _,n,labels=row.split(' ',2)
    countries=[k for k,r in merged.items() if r['comparison']==cert]
    assert int(n)==len(countries) and labels==(', '.join(countries) or '—')
print('Verified all reader agreement cells, adjudicated categories, margins and focal lists.')
