"""Summarise two independent codings of published jurisdiction descriptions."""
import csv, hashlib, sys
from collections import Counter
from pathlib import Path
ROOT=Path(__file__).resolve().parent
if len(sys.argv)>1:
    assert hashlib.sha256(Path(sys.argv[1]).read_bytes()).hexdigest()=='486cd2d13fdee8d3c672603bde9cf2d2ccc21aa46e8beb6c20eff34c67c20792'
assert hashlib.sha256((ROOT/'PLAN.md').read_bytes()).hexdigest()=='0abef3c3f0ce58fdd15d0ca4e818da4cc89c76bbf4f600d4e605634f31617446'
def read(key):
    with (ROOT/key).open(encoding='utf8',newline='') as stream:
        rows=list(csv.DictReader(stream))
    assert [int(r['row']) for r in rows]==list(range(1,18))
    assert len({r['jurisdiction'] for r in rows})==len(rows)
    return rows
def label(r):
    status=r['status']
    codes=set(r['types'])-{'-'}
    assert status in ('A','U','P','M') and codes<=set('RCHFEU') and r['reason']
    assert (''.join(sorted(codes)) or '-')==r['types']
    if status!='A': return {'U':'unclear','P':'proposal','M':'monitoring'}[status]
    if not codes or 'U' in codes: return 'unclear'
    peer=bool(codes & set('RC'))
    independent=bool(codes & set('HFE'))
    return 'mixed' if independent and peer else ('peer' if peer else 'independent')
def save(name,rows):
    with (ROOT/name).open('w',encoding='utf8',newline='') as f:
        out=csv.DictWriter(f,fieldnames=list(rows[0]),lineterminator='\n')
        out.writeheader()
        out.writerows(rows)
a,b=read('reader1.csv'),read('reader2.csv')
paired=[]
for r,s in zip(a,b):
    assert r['jurisdiction']==s['jurisdiction']
    la,lb=label(r),label(s)
    same=r['status']==s['status']
    paired.append(dict(row=r['row'],jurisdiction=r['jurisdiction'],reader1=la,reader2=lb,
                  status_agreement=int(same),exact=int(same and r['types']==s['types']),
                  joint=la if same and la==lb else 'disputed'))
save('comparison.csv',paired)
counts={col:Counter(x[col] for x in paired) for col in ['reader1','reader2','joint']}
totals=[]
definite=('independent','peer','mixed')
open_n=counts['joint']['unclear']+counts['joint']['disputed']
for k in definite+('monitoring','proposal','unclear','disputed'):
    x=dict(category=k,**{col:n[k] for col,n in counts.items()})
    x['max_with_unresolved']=x['joint']+open_n if k in definite else ''
    totals.append(x)
save('counts.csv',totals)
for key in ['status_agreement','exact']:
    print(key,sum(r[key] for r in paired),'of',len(paired))
print('unresolved',open_n,'of',len(paired))
