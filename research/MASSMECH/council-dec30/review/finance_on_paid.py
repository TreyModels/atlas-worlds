"""Independent vertex check of published SACMEQ II tables. Print aggregate results only."""
import argparse
import hashlib
import itertools
from collections import Counter
from decimal import Decimal as D
from pathlib import Path
import csv
from statistics import NormalDist
import pymupdf

FAMILY = 56
Z = D(str(NormalDist().inv_cdf(1-.05/(2*FAMILY))))

def source(path, expected, pages):
    if hashlib.sha256(path.read_bytes()).hexdigest() != expected:
        raise ValueError('Wrong public source version: '+path.name)
    with pymupdf.open(path) as doc:
        return [' '.join(doc[n-1].get_text().split()) for n in pages]

def read(passos, kenya):
    plan = Path(__file__).resolve().parents[1]/'paid_lessons'/'PLAN.md'
    assert hashlib.sha256(plan.read_bytes()).hexdigest()=='a314940b980a0f57ec17384d7a747b4229ad061add144628681ab51083ef88e9'
    pop, weights, table, denom = source(passos,
        '879eb54cf9e228cb2478cf1e141c7548ef5a4612bb086c645f24834af2c63482',[137,142,217,218])
    assert 'All pupils at Grade 6 level' in pop and 'registered mainstream primary school' in pop
    assert 'Weighted data was used' in weights and 'missing data' in weights
    assert 'extra tuition outside school hours' in table and 'Table 7.10' in table
    assert 'pupils in Grade 6 that received extra tuition' in denom
    # Read rows spatially to avoid depending on the PDF's text order.
    rows={}
    with pymupdf.open(passos) as doc:
        words=[(x,y,v) for x,y,_,_,v,*_ in doc[216].get_text('words') if 463<y<700]
        for y0 in sorted(y for x,y,v in words if x<90):
            tokens=sorted((x,v) for x,y,v in words if abs(y-y0)<2)
            name=' '.join(v for x,v in tokens if x<190)
            cells=tuple(D(v) for x,v in tokens if x>=190)
            assert len(cells)==8 and name not in rows
            rows[name]=cells
    assert len(rows)*4==FAMILY and {'Tanzania','Zanzibar'}<=set(rows)
    questions,a,b=source(kenya,'ef6d4cc7aebd16e116911825e12fe60b4a6c4f63ccb98593d524eca5833bc8e1',[107,176,177])
    assert 'SII: P31' in questions and 'SII: P32' in questions
    assert 'Table 3.17' in a and 'Table 3.18' in b
    national=a.rsplit('Kenya ',1)[1].split()[-2:] + b.rsplit('Kenya ',1)[1].split()
    assert rows['Kenya']==tuple(map(D,national))
    return rows

def rectangle(cells,z):
    intervals=[]
    for p,e in zip(cells[::2],cells[1::2]):
        width=D('.05')+z*(e+D('.005'))
        intervals.append((max(D(0),p-width),min(D(100),p+width)))
    return intervals

def vertices(box):
    # Intersect each edge of the three-dimensional payment box with the sum plane.
    points=set()
    for free in range(3):
        other=[i for i in range(3) if i!=free]
        for a,b in itertools.product(*(box[i] for i in other)):
            v=[a,b]
            v.insert(free,100-a-b)
            if box[free][0]<=v[free]<=box[free][1]:
                points.add(tuple(v))
    return points

def paid(box,missing):
    # Unknown respondents and unobserved recipients may each range from none to all paid.
    vals=[t*((1-missing)*(y+u*unknown)+missing*unseen)/100
          for t,(y,n,u),unknown,unseen in itertools.product(
              box[0],vertices(box[1:]),(0,1),(0,100))]
    return min(vals),max(vals)

def order(i,j):
    return int(i[0]>j[1])-int(i[1]<j[0])

def verify(answers,verdicts):
    path=Path(__file__).resolve().parents[1]/'paid_lessons'/'results'
    with (path/'bounds.csv').open() as f:
        for r in csv.DictReader(f):
            key=(r['method'],int(r['missing_pct']),r['system'])
            assert not r['exclusion']
            for col,v in zip(('all_low','all_high','paid_low','paid_high'),answers.pop(key)):
                assert abs(D(r[col])-v)<=D('.00000051'),(key,col,v,r[col])
    with (path/'pairs.csv').open() as f:
        for r in csv.DictReader(f):
            key=(r['method'],int(r['missing_pct']),*sorted((r['first'],r['second'])))
            assert r['result']==verdicts.pop(key),key
    assert not answers and not verdicts
    print('All 84 system scenarios and 546 pair classifications match.')

def run(rows,detail,check):
    answers,verdicts={},{}
    excluded=[s for s,v in rows.items() if not vertices(rectangle(v,D(0))[1:])]
    print('Bonferroni z',Z,'excluded',excluded)
    for case,z in [('simultaneous',Z),('rounding',D(0))]:
        boxes={s:rectangle(v,z) for s,v in rows.items()}
        if detail:
            for name,box in boxes.items():
                for margin,(lo,hi) in zip('TYNU',box):
                    print('margin',case,name,margin,lo,hi,sep='\t')
        for m in [D(0),D('.10'),D('.25')]:
            ranges={s:paid(v,m) for s,v in boxes.items() if s not in excluded}
            for k,v in ranges.items():answers[case,int(m*100),k]=(*boxes[k][0],*v)
            counts=Counter()
            for i,j in itertools.combinations(ranges,2):
                sign=order(boxes[i][0],boxes[j][0])*order(ranges[i],ranges[j])
                label={-1:'reversed',0:'unresolved',1:'concordant'}[sign]
                counts[label]+=1
                verdicts[(case,int(m*100),*sorted((i,j)))]='same' if sign>0 else label
                if detail: print('pair',case,m,i,j,label,sep='\t')
                if sign<0: print('reversed',case,m,i,j)
            print(case,m,dict(counts))
            if detail:
                for name,(lo,hi) in ranges.items():
                    print('paid',case,m,name,lo,hi,sep='\t')

    if check:verify(answers,verdicts)

if __name__=='__main__':
    p=argparse.ArgumentParser()
    p.add_argument('passos',type=Path)
    p.add_argument('kenya',type=Path)
    p.add_argument('--detail',action='store_true')
    p.add_argument('--check',action='store_true')
    args=p.parse_args()
    run(read(args.passos,args.kenya),args.detail,args.check)
