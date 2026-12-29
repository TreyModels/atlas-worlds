"""Arithmetic limits on pairings in two published registers. State-level data only."""
import os
for key in ['OPENBLAS_NUM_THREADS','VECLIB_MAXIMUM_THREADS','OMP_NUM_THREADS','MKL_NUM_THREADS']:
    os.environ[key]='1'
from pathlib import Path
from hashlib import sha256
from io import BytesIO
import csv,sys,re
import openpyxl
import pymupdf
root=Path(__file__).resolve().parent
def load(path,digest):
    b=Path(path).read_bytes()
    assert sha256(b).hexdigest()==digest,path
    return b
load(root/'PLAN.md','5e002a51ec101232772ca18a19b277b42a7d32adedaaa54e8990fe1cff80a3b6')
de=load(sys.argv[1],'eb098252de1271c07e7ae03d28dd648ea5a60c3f99b036e7c39b92c092dd1e05')
at=load(sys.argv[2],'e4e0cb65667ed4ba13c24c346464697fc4a9d8133717e6ad20b1787bf541417c')
def save(name,records):
    with (root/name).open('w',encoding='utf-8',newline='') as f:
        w=csv.DictWriter(f,fieldnames=list(records[0].keys()),lineterminator='\n')
        w.writeheader()
        w.writerows(records)
def german(b):
    book=openpyxl.load_workbook(BytesIO(b),read_only=True,data_only=True)
    ws=list(book['Übersicht'].values)
    assert ws[5][6]=='unbesetzt' and ws[5][12]=='unversorgt'
    output=[]
    for j in [*range(8,24),26,27]:
        r=ws[j-1]
        values=[r[i-1] for i in (4,7,9,10,11,12,13)]
        if j==26 and values[3]=='.':values[3]=None
        assert all(v is None or (type(v) is int and v>=0 and v%3==0) for v in values)
        d,v,i,c,k,l,m=values
        gaps=(k-l-m,d-c-v if c!=None else None,i-c-k if c!=None else None)
        assert all(x is None or abs(x)<=6 for x in gaps)
        output.append(dict(row=j,area=r[1],places=v,unplaced=m,alternative=l,searching=k,
              contracts=c,total_supply=d,total_demand=i,seek_gap=gaps[0],supply_gap=gaps[1],demand_gap=gaps[2]))
    assert len({r['area'] for r in output[:16]})==16
    save('germany.csv',output)
    return output
def austrian(b):
    names=['gesamt','Burgenland','Kärnten','Niederösterreich','Oberösterreich','Salzburg',
           'Steiermark','Tirol','Vorarlberg','Wien']
    cols=[]
    with pymupdf.open(stream=b,filetype='pdf') as pdf:
        for j in [1,2]:
            words=pdf[j].get_text('words')
            assert any(w[4]=='Bestand' and 210<w[0]<230 for w in words)
            col={}
            for name in names:
                y,=[w[1] for w in words if w[0]<100 and w[4]==name and 165<w[1]<340]
                x,=[w[4] for w in words if 210<w[0]<250 and abs(w[1]-y)<2]
                assert re.fullmatch(r'\d{1,3}(\.\d{3})*',x)
                if name=='gesamt':assert x in pdf[0].get_text()
                col[name]=int(x.replace('.',''))
            assert sum(col[n] for n in names[1:])==col['gesamt']
            cols.append(col)
    output=[dict(area=n,places=cols[1][n],available=cols[0][n]) for n in names[1:]+names[:1]]
    save('austria.csv',output)
    return output
def limits(v,a):
    N=min(sum(v),sum(a))
    R=sum(min(i,j) for i,j in zip(v,a))
    assert N-R==min(sum(max(i-j,0) for i,j in zip(x,y)) for x,y in [(v,a),(a,v)])
    assert 0<=R<=N
    return N,R
states=[];totals=[];envelopes=[]
def account(label,table,key,n,d):
    regions=table[:n]
    v=[r['places'] for r in regions]
    a=[r[key] for r in regions]
    country=table[-1]
    V,A=country['places'],country[key]
    print(label,'national places, seekers',V,A,'national V-A',V-A)
    for rec in [*regions,country]:
        assert min(rec['places'],rec[key])>=0
    for rec,i,j in zip(regions,v,a):
        delta=i-j
        states.append(dict(sample=label,area=rec['area'],openings=i,seekers=j,
            both=int(min(i,j)>0),places_less_seekers=delta,possible=min(i,j),
            excess_openings=max(delta,0),excess_seekers=max(-delta,0),
            sign_robust=int(abs(delta)>2*d or d==0),coexist_robust=int(min(i,j)>d)))
    N,R=limits(v,a)
    totals.append(dict(sample=label,national_openings=V,national_seekers=A,national_diff=V-A,
        national_diff_min=V-A-2*d,national_diff_max=V-A+2*d,
        assigned_openings=sum(v),assigned_seekers=sum(a),assigned_diff=sum(v)-sum(a),
        opening_residual=V-sum(v),seeker_residual=A-sum(a),
        states=n,both=sum(min(i,j)>0 for i,j in zip(v,a)),more_places=sum(i>j for i,j in zip(v,a)),
        more_seekers=sum(i<j for i,j in zip(v,a)),ties=sum(i==j for i,j in zip(v,a)),
        N=N,R=R,lost=N-R,share_R_over_N=round(R/N,9) if N else None,
        openings_after_N=sum(v)-N,seekers_after_N=sum(a)-N,openings_after_R=sum(v)-R,seekers_after_R=sum(a)-R))
    # Endpoints for the two monotone functions. Cross endpoints for conservative bounds.
    down=lambda arr:[max(x-d,0) for x in arr]
    up=lambda arr:[x+d for x in arr]
    n0,r0=limits(down(v),down(a))
    n1,r1=limits(up(v),up(a))
    envelopes.append(dict(sample=label,margin=d,N_low=n0,N_high=n1,R_low=r0,R_high=r1,
        lost_low=max(0,n0-r1),lost_high=n1-r0,share_low=round(r0/n1,9) if n1 else None,
        share_high=round(min(1,r1/n0),9) if n0 else None,
        assigned_diff_low=sum(down(v))-sum(up(a)),assigned_diff_high=sum(up(v))-sum(down(a))))
    print(label,'assigned V,A; residuals',sum(v),sum(a),V-sum(v),A-sum(a),'N,R',N,R)
    print('uncertain state signs',[r['area'] for r in states if r['sample']==label and not r['sign_robust']])
    print('uncertain positive pair',[r['area'] for r in states if r['sample']==label and not r['coexist_robust']])
g=german(de)
a=austrian(at)
account('DE no alternative',g,'unplaced',16,2)
account('DE all searching',g,'searching',16,2)
account('AT available',a,'available',9,0)
save('states.csv',states)
save('limits.csv',totals)
save('rounding.csv',envelopes)
