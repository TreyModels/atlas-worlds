"""Cross-classify four decisions reported to OECD. No inference about actual hiring."""
from pathlib import Path
import os
for name in ('OPENBLAS_NUM_THREADS','OMP_NUM_THREADS','VECLIB_MAXIMUM_THREADS','MKL_NUM_THREADS'):
    os.environ[name]='1'
from openpyxl import load_workbook
from collections import Counter
from hashlib import sha256
import csv,sys,io
root=Path(__file__).resolve().parent
def verify(path,digest):
    raw=path.read_bytes()
    assert sha256(raw).hexdigest()==digest,path
    return raw
verify(root/'PLAN.md','bee7c4cfbe849f1dbc932ff60b73e64f357d41e407a4b8372f2e36c5297e7a3b')
verify(root/'INVENTORY.md','c9049e745e7e73d8d6584d50f006092cd0ac82a22d3243dcd3fd3f9370803ff0')
raw=verify(Path(sys.argv[1]),'1cab45d1d2e97ed826de16281fa0df5ce1f521a43433a8141e57d2a38445132f')
book=load_workbook(io.BytesIO(raw),data_only=True,read_only=True)
def get(sheet):
    return [[str(x or '').strip() for x in row] for row in book[sheet].iter_rows(max_row=66,max_col=17,values_only=True)]
people=get('Table D6.6a (web only)')
money=get('Table D6.8 (web only)')
def save(name,rows):
    with (root/name).open('w',encoding='utf-8',newline='') as f:
        out=csv.DictWriter(f,fieldnames=rows[0].keys(),lineterminator='\n')
        out.writeheader()
        out.writerows(rows)
levels={'School':'school','Central':'central','State':'state','Regional':'region','Sub-regional':'subregion',
        'Local':'local','Multiple levels':'multi','m':'missing'}
modes={'After consultation':'consult','In full autonomy':'full','Other':'other',
       'Within framework':'rules','m':'missing'}
def pair(a,b):
    if 'missing' in (a,b):return 'missing'
    if 'multi' in (a,b):return 'unresolved'
    return 'same' if a==b else 'different'
rows=[]
items=['hire','pay','allocate','use']
for i in [*range(15,48),*range(50,54),*range(56,67)]:
    h=people[i-1]
    a=money[i-2]
    assert h[0]==a[0] and h[0],(h[0],a[0])
    r=dict(jurisdiction=h[0],personnel_row=i,resource_row=i-1)
    for (table,pos),item in zip([(h,2),(h,14),(a,2),(a,11)],items):
        level,mode,detail=table[pos:pos+3]
        r[item]=levels[level]
        r[item+'_mode']=modes[mode]
        if not detail and modes[mode] in ('consult','rules'):
            detail='unknown'
        r[item+'_detail']=detail.replace('(with multiple levels)','consult:multi').replace('(set by ','rule:').replace('(with ','consult:').replace(' level)','').replace('(m)','unknown')
    r['complete']=int(all(r[item]!='missing' and r[item+'_mode']!='missing' for item in items))
    for item in items[1:]:
        r['hire_vs_'+item]=pair(r['hire'],r[item]) if r['complete'] else 'missing'
    rows.append(r)
assert len({r['jurisdiction'] for r in rows})==len(rows)==48
save('classification.csv',rows)
data=[r for r in rows if r['complete']]
print('Reported jurisdictions',len(rows),'matched',len(data))
print('Incomplete:',', '.join(r['jurisdiction'] for r in rows if not r['complete']))
def distribution(group,field):
    return ', '.join(f'{a} {b}' for a,b in sorted(Counter(r[field] for r in group).items()))
groups=[('all',data)]
for item in ('hire','pay'):
    g=[r for r in data if r[item]=='school']
    groups.extend([(item+' at school',g),(item+' at school with autonomy',[r for r in g if r[item+'_mode']=='full'])])
for label,group in groups:
    print(label,len(group))
    for item in items: print(' ',item,distribution(group,item),'|',distribution(group,item+'_mode'))
singles=set(levels.values())-{'multi','school','missing'}
tabs=[]
for item in items[1:]:
    print(item,distribution(data,'hire_vs_'+item))
    for h in list(levels.values())[:-1]:
        row=dict(other_item=item,hire=h)
        for other in list(levels.values())[:-1]:
            row[other]=sum(r['hire']==h and r[item]==other for r in data)
        tabs.append(row)
    for x,y in [('hire',item),(item,'hire')]:
        print(x,'school and',y,'other single',sum(r[x]=='school' and r[y] in singles for r in data))
save('tables.csv',tabs)
for label,pred in [('School hires, other single levels allocate and set salary',
                    lambda r:r['hire']=='school' and r['allocate'] in singles and r['pay'] in singles),
                   ('All four school',lambda r:all(r[k]=='school' for k in items)),
                   ('All four school autonomous',lambda r:all(r[k]=='school' and r[k+'_mode']=='full' for k in items))]:
    ns=[r['jurisdiction'] for r in data if pred(r)]
    print(label,len(ns),', '.join(ns) or '—')
