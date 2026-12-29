"""Report bounds on participation in paid extra lessons using two public reports.

No pupil records, models of motives or imputation of uncertain payment.
"""
import argparse, csv, hashlib, itertools, re, statistics
from pathlib import Path
from collections import Counter
import pymupdf

ROOT = Path(__file__).resolve().parent
def check_file(path, sha):
    if hashlib.sha256(path.read_bytes()).hexdigest() != sha:
        raise ValueError('Input digest mismatch: '+path.name)

def extract(path):
    check_file(path/'mozambique.pdf','879eb54cf9e228cb2478cf1e141c7548ef5a4612bb086c645f24834af2c63482')
    check_file(path/'kenya.pdf','ef6d4cc7aebd16e116911825e12fe60b4a6c4f63ccb98593d524eca5833bc8e1')
    def page(pdf,k):
        return " ".join(pdf[k-1].get_text().split())
    with pymupdf.open(path/'mozambique.pdf') as thesis:
        assert 'Weighted data was used' in page(thesis,142)
        assert 'of the pupils in Grade 6 that received extra tuition' in page(thesis,218)
        t = page(thesis,217).rsplit('Table 7.10',1)[1].split('SACMEQ')[0]
        assert 'Extra tuition on any subject' in t
        entries = re.findall(r'([A-Z][a-z]+(?: Africa)?)((?: \d+\.\d \d+\.\d\d){4})',t)
        data = {country:list(map(float,s.split())) for country,s in entries}
        assert len(entries)==len(data)==14 and {'Zanzibar','Tanzania','South Africa'}<=set(data)
    with pymupdf.open(path/'kenya.pdf') as kenya:
        t1,t2 = page(kenya,176), page(kenya,177)
        assert '3.17' in t1 and '3.18' in t2
        national = list(map(float,t1.rsplit('Kenya ',1)[1].split()[2:]+t2.rsplit('Kenya ',1)[1].split()))
        assert len(national)==8 and national==data['Kenya']
    return data

def bounds(row,z,missing):
    limits=[]
    for p,se in zip(row[::2],row[1::2]):
        half=.05 + z*(se+.005)
        limits.append((max(0,p-half),min(100,p+half)))
    (t0,t1),(y0,y1),(n0,n1),(u0,u1)=limits
    if y0+n0+u0>100+1e-9 or y1+n1+u1<100-1e-9:
        return None
    # Minimize Y (N) separately using the highest feasible sum of N+U (Y+U).
    yes_min=max(y0,100-n1-u1)
    no_min=max(n0,100-y1-u1)
    # Allocate all unreported recipients in each adverse direction.
    low=t0*(1-missing)*yes_min/100
    high=t1*(1-(1-missing)*no_min/100)
    assert 0<=low<=high<=t1+1e-9
    return (t0,t1,low,high)

def order(alo,ahi,blo,bhi):
    return int(alo>bhi+1e-9)-int(blo>ahi+1e-9)

def status(x):
    return {1:'first higher',0:'unresolved',-1:'second higher'}[x]

def compare(a,b):
    if a is None or b is None:
        return 'unknown','unknown','excluded'
    any_lessons=order(*a[:2],*b[:2])
    paid=order(*a[2:],*b[2:])
    outcome={-1:'reversed',1:'same',0:'unresolved'}[any_lessons*paid]
    return status(any_lessons),status(paid),outcome

def save(dest,name,rows):
    with (dest/(name+'.csv')).open('w',encoding='utf-8',newline='') as f:
        w=csv.DictWriter(f,fieldnames=rows[0].keys(),lineterminator='\n')
        w.writeheader()
        w.writerows(rows)

def run(raw,dest):
    check_file(ROOT/'PLAN.md','a314940b980a0f57ec17384d7a747b4229ad061add144628681ab51083ef88e9')
    data=extract(raw)
    dest.mkdir(parents=True,exist_ok=True)
    z95=statistics.NormalDist().inv_cdf(1-.05/(2*4*len(data)))
    excluded={country for country,row in data.items() if bounds(row,0,0) is None}
    summary,estimates,comparisons=[],[],[]
    for method,z in [('rounding',0),('simultaneous',z95)]:
        for q in (0,.1,.25):
            scenario=dict(method=method,missing_pct=round(q*100))
            intervals={}
            for country,row in data.items():
                a=None if country in excluded else bounds(row,z,q)
                intervals[country]=a
                fields=dict(zip(['all_low','all_high','paid_low','paid_high'],
                                [f'{k:.6f}' for k in a] if a else ['']*4))
                estimates.append(dict(**scenario,system=country,**fields,
                                      exclusion='inconsistent payment percentages' if a is None else ''))
            counts=Counter()
            for i,j in itertools.combinations(data,2):
                any_order,paid_order,result=compare(intervals[i],intervals[j])
                counts[result]+=1
                comparisons.append(dict(**scenario,first=i,second=j,any_order=any_order,
                                        paid_order=paid_order,result=result))
            summary.append(dict(**scenario,critical=f'{z:.7f}',pairs=sum(counts.values()),
                                **{k:counts[k] for k in ('same','reversed','unresolved','excluded')}))
    save(dest,'bounds',estimates)
    save(dest,'pairs',comparisons)
    save(dest,'summary',summary)

if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('raw',type=Path,help='Directory containing the two pinned PDFs')
    p.add_argument('--out',type=Path,default=ROOT/'results')
    args=p.parse_args()
    run(args.raw,args.out)
