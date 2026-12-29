"""PISA 2022 II.B1.6.29. Only summary estimates for economies and their published SEs."""
import os
for key in ('OPENBLAS_NUM_THREADS','OMP_NUM_THREADS','MKL_NUM_THREADS','VECLIB_MAXIMUM_THREADS'):
    os.environ[key]='1'
from pathlib import Path
from hashlib import sha256
from statistics import NormalDist
import math, csv, sys, openpyxl

home=Path(__file__).resolve().parent
assert sha256((home/'PLAN.md').read_bytes()).hexdigest()=='027025d31894b438fd6c0c28ad23975f1930f6e070c26396ab3002f29b8a9b3f'
path=Path(sys.argv[1])
assert sha256(path.read_bytes()).hexdigest()=='a664b8c06cec44722b01426da97a11dbcbfe817056faec1ce0872597462d7b84'
with path.open('rb') as f:
    w=openpyxl.load_workbook(f,read_only=True,data_only=True)
    rows=list(w['Table II.B1.6.29'].values)
    w.close()

def save(file,records):
    with (home/file).open('w',newline='',encoding='utf-8') as f:
        wr=csv.DictWriter(f,fieldnames=records[0].keys(),lineterminator='\n')
        wr.writeheader()
        wr.writerows(records)
def number(v):return type(v) in (int,float) and math.isfinite(v)
def classify(lo,hi,zero):
    if hi<0:return 'down'
    if lo>0:return 'up'
    return zero
def fmt(r):
    return {k:round(v,10) if isinstance(v,float) else v for k,v in r.items()}
criteria={'academic':1,'residence':16}
assert 'principals' in rows[2][0] and 'sometimes or always' in rows[5][1]
for k,j in criteria.items():
    assert len({rows[7][j+n] for n in [0,18,36]})==1
    assert k in rows[7][j].lower()
    assert all(rows[8][j+n+1]=='S.E.' for n in [0,18,36])
source=[]
for i in (*range(11,48),*range(50,94)):
    row=rows[i-1]
    name=row[0]
    r={'row':i,'system':name,'caution':int('*' in name),'restricted_ukraine':int('Ukrain' in name)}
    problems=[]
    for k,j in criteria.items():
        for label,n in [('2018',0),('2022',18),('change',36)]:
            for is_se in [0,1]:
                v=row[j+n+is_se]
                field=k+'_'+label+('_se' if is_se else '')
                r[field]=v
                if not number(v) or (is_se and v<=0) or (not is_se and n<36 and not 0<=v<=100):
                    problems.append(field+'='+str(v))
        dif=[r[k+'_'+l] for l in ('2018','2022','change')]
        if all(number(v) for v in dif) and abs(dif[1]-dif[0]-dif[2])>.01:
            problems.append(k+' inconsistent difference')
    r['reason']=' | '.join(problems)
    source.append(r)
assert len(set(r['system'] for r in source))==len(source)==81
save('coverage.csv',source)
sample=[r for r in source if not r['reason']]
print('Sample',len(sample),'of',len(source))
if len(sample)<30:raise SystemExit('Insufficient coverage')
cuts=dict(raw=0,pointwise=NormalDist().inv_cdf(.975),simultaneous=NormalDist().inv_cdf(1-.05/(2*162)))
print('Interval multipliers',cuts)
table=[]
for r in sample:
    d={n:r[n] for n in ('system','row','caution','restricted_ukraine')}
    for k in criteria:
        estimate=r[k+'_change']
        se=r[k+'_change_se']
        d[k+'_change']=estimate
        d[k+'_se']=se
        for key,q in cuts.items():
            low=estimate-q*se
            high=estimate+q*se
            prefix=k+'_'+key
            if key!='raw':
                d[prefix+'_lower']=low
                d[prefix+'_upper']=high
            d[prefix]=classify(low,high,'tie' if key=='raw' else 'uncertain')
    table.append(fmt(d))
save('intervals.csv',table)
summary=[]
for label,group in [('all',table),('no_star_or_Ukraine',[r for r in table if not r['caution'] and not r['restricted_ukraine']])]:
    print(label,len(group))
    for key in cuts:
        states=['down','up','tie' if key=='raw' else 'uncertain']
        cells=[]
        for a in states:
            row=[]
            for b in states:
                names=[r['system'] for r in group if r['academic_'+key]==a and r['residence_'+key]==b]
                summary.append(dict(sample=label,rule=key,academic=a,residence=b,count=len(names),names=' | '.join(names)))
                row.append(len(names))
                if a!='uncertain' and b!='uncertain' and key=='simultaneous' and names:
                    print(a,b,' | '.join(names))
            cells.append(row)
        assert sum(map(sum,cells))==len(group)
        print(key,states,cells)
save('cross.csv',summary)
