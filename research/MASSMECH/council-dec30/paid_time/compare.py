"""OECD published aggregates only. See SOURCES.md. Python >=3.10, xlrd 2.0.2."""
from pathlib import Path
from hashlib import sha256
from statistics import NormalDist,median
import csv, math, sys, xlrd
from collections import Counter
root=Path(__file__).resolve().parent
path=Path(sys.argv[1])
assert sha256(path.read_bytes()).hexdigest()=='905e0de4cc1a4de86b9057977886de2eade64db5a2b9f1a05e7a28e7c192dfe4'
assert sha256((root/'PLAN.md').read_bytes()).hexdigest()=='8a68bc254819d81895a6aca21b5d89fda59297c142e14b92b7243c01c0a86bae'
s=xlrd.open_workbook(str(path),on_demand=True).sheet_by_name('Table IV.3.28 (web)')
starts={'C':85,'H':1,'T':57} # zero based
assert 'commercial' in s.cell_value(11,85) and 'personal tutor' in s.cell_value(11,57)
for a,j in starts.items():
    assert [s.cell_value(12,j+i*2).split()[0] for i in range(4)]==['Bottom','Second','Third','Top']
def save(filename,rows):
    with (root/filename).open('w',newline='') as file:
        w=csv.DictWriter(file,fieldnames=rows[0].keys(),lineterminator='\n')
        w.writeheader()
        for r in rows:w.writerow({k:round(x,10) if type(x)==float else x for k,x in r.items()})
frame=[];est=[]
for n in [*range(16,50),*range(52,83)]:
    d=dict(system=s.cell_value(n-1,0).strip(),group='OECD' if n<50 else 'partner',excel=n)
    errors=[]
    for a,j in starts.items():
        for q in range(1,5):
            for offset,suffix in enumerate(['','se']):
                idx=j+2*(q-1)+offset
                cell=s.cell(n-1,idx)
                x=cell.value
                key=a+str(q)+suffix
                d[key]=x
                if cell.ctype!=xlrd.XL_CELL_NUMBER or not math.isfinite(x) or (x<=0 if offset else not 0<=x<=168):
                    errors.append(key)
    d['exclude']=' '.join(errors)
    frame.append(d)
assert len({row['system'] for row in frame})==65
# Keep source precision in the archive as well as the calculations.
with (root/'source.csv').open('w',newline='') as out:
    w=csv.DictWriter(out,fieldnames=frame[0].keys(),lineterminator='\n')
    w.writeheader()
    w.writerows(frame)
ok=[r for r in frame if not r['exclude']]
print('Eligible',len(ok),'excluded',[r['system'] for r in frame if r['exclude']])
assert len(ok)>=30
q=NormalDist().inv_cdf
z={'estimate':0,'marginal':q(.975),'joint':q(1-.025/390)}
print('Critical values',z)
def contrasts(d,k):
    limits={}
    for a in starts:
        for p in (1,4):
            key=a+str(p)
            b=d[key];se=d[key+'se']
            limits[key]=(max(0,b-k*se),min(168,b+k*se))
    def subtract(a,b):return a[0]-b[1],a[1]-b[0]
    def multiply(a,b):return a[0]*b[0],a[1]*b[1]
    disp={a:subtract(limits[a+'4'],limits[a+'1']) for a in starts}
    disp['extra_hours']=subtract(disp['C'],disp['H'])
    disp['cross_product']=subtract(multiply(limits['C4'],limits['H1']),multiply(limits['C1'],limits['H4']))
    return disp
def sign(pair):
    l,h=pair
    return '+' if l>0 else ('-' if h<0 else '0' if h==l==0 else '?')
both=[]
for d in ok:
    results={mode:contrasts(d,k) for mode,k in z.items()}
    rows={}
    for a,(v,v2) in results['estimate'].items():
        assert v==v2
        row=dict(system=d['system'],group=d['group'],contrast=a,estimate=v,raw=sign((v,v)))
        for mode in ['marginal','joint']:
            l,u=results[mode][a]
            assert l<=v<=u
            row.update({mode+'_lo':l,mode+'_hi':u,mode:sign((l,u))})
        est.append(row)
        rows[a]=row
    a=rows['extra_hours'];r=rows['cross_product']
    both.append(dict(system=d['system'],group=d['group'],additive=a['estimate'],proportional_cross_product=r['estimate'],
                opposite=int(a['estimate']*r['estimate']<0),additive_sign=a['joint'],product_sign=r['joint']))
save('contrasts.csv',est)
save('scales.csv',both)
summary=[]
for g in ('all','OECD','partner'):
    subset=[r for r in est if g in ('all',r['group'])]
    for name in ('C','H','T','extra_hours','cross_product'):
        e=[r for r in subset if r['contrast']==name]
        agg=dict(group=g,contrast=name,n=len(e),median=median(r['estimate'] for r in e))
        for k in ('raw','marginal','joint'):
            p=Counter(r[k] for r in e)
            for si,desc in [('+','up'),('-','down'),('0','tie'),('?','unclear')]:
                agg[k+'_'+desc]=p[si]
        agg['min_positive']=sum(r['joint_lo']>0 for r in e)
        agg['max_positive']=sum(r['joint_hi']>0 for r in e)
        summary.append(agg)
    switches=[r for r in both if r['opposite'] and g in ('all',r['group'])]
    print(g,'opposite raw signs',len(switches))
save('summary.csv',summary)
