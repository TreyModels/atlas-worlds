"""Reconcile two independent readings of public UNICEF birth profiles. Python 3.9+."""
from collections import Counter
from pathlib import Path
import csv, hashlib, sys
root=Path(__file__).resolve().parent

def read(name):
    with (root/name).open(encoding='utf-8-sig',newline='') as f:
        return list(csv.DictReader(f))
def save(name,rows):
    with (root/name).open('w',encoding='utf-8',newline='') as f:
        w=csv.DictWriter(f,fieldnames=rows[0].keys(),lineterminator='\n')
        w.writeheader()
        w.writerows(rows)
def confirm(name,digest):
    assert hashlib.sha256((root/name).read_bytes()).hexdigest()==digest, name
confirm('PLAN.md','ada6dfa59c134f015fc300cdc9010cbe903665d794162c9e290e8f60fc10b092')
confirm('directory.csv','bcfbcb607a2074511bf0fac417bb410ad7fede57ce31f9154778a329b37714f7')
directory=read('directory.csv')
names=[r['directory_name'] for r in directory]
assert len(set(names))==len(names)==46
allowed=dict(access='read partial missing',education='listed omitted conditional unknown',
             scope='general enrolment exams both other unknown',registration='free charged mixed unknown',
             certificate='first_charge general_charge free mixed unknown',late='yes no conditional unknown',
             substitute='accepted ruled_out unknown')
def load(name):
    rows=read(name)
    assert [r['directory_name'] for r in rows]==names, name
    for link,r in zip(directory,rows):
        assert list(r)==['directory_name','url',*allowed,'notes'],r
        assert r['url'] in (link['short_url'],link['directory_url']),r
        for k,levels in allowed.items():
            assert r[k] in levels.split(),(r['directory_name'],k,r[k])
            if r['access']=='missing' and k!='access':assert r[k]=='unknown'
    return rows
a,b=load('reader1.csv'),load('reader2.csv')
agreement=[]
for k in allowed:
    pairs=[(x[k],y[k]) for x,y in zip(a,b)]
    known=[(x,y) for x,y in pairs if 'unknown' not in (x,y)]
    agreement.append(dict(field=k,total=len(pairs),agreed=sum(x==y for x,y in pairs),
                          both_coded=len(known),agree_both_coded=sum(x==y for x,y in known)))
save('agreement.csv',agreement)
if '--inspect' in sys.argv:
    for x,y in zip(a,b):
        differences=[(k,x[k],y[k]) for k in allowed if x[k]!=y[k]]
        if differences:print(x['directory_name'],differences)
    raise SystemExit
ledger=read('decisions.csv')
changes={}
for r in ledger:
    c,k=r['directory_name'],r['field']
    assert c in names and k in allowed and (c,k) not in changes
    assert r['reason'].strip() and r['decision'] in allowed[k].split()
    changes[c,k]=r
out=[]
for x,y in zip(a,b):
    c=x['directory_name']
    row=dict(directory_name=c,url=x['url'])
    for k in allowed:
        if (c,k) in changes:row[k]=changes[c,k]['decision']
        else:
            assert x[k]==y[k],(c,k,x[k],y[k])
            row[k]=x[k]
    if row['access']=='missing': assert all(row[k]=='unknown' for k in allowed if k!='access')
    assert row['education']!='omitted' or row['scope']=='unknown'
    target=row['education']=='listed' and row['registration']=='free'
    row['comparison']=row['certificate'] if target else 'outside'
    out.append(row)
save('profiles.csv',out)
sub=[r for r in out if r['comparison']!='outside']
for label,rows in [('directory',out),('education listed',[r for r in out if r['education']=='listed']),
                   ('education listed and ordinary registration free',sub)]:
    print(label,len(rows))
    for k in allowed:
        print(' ',k,', '.join(f'{key}={val}' for key,val in sorted(Counter(r[k] for r in rows).items())))
for name in allowed['certificate'].split():
    cases=[r['directory_name'] for r in sub if r['certificate']==name]
    print(name,len(cases),', '.join(cases) or '—')
print('All listed-education cases with initial filing free are classified above.')
