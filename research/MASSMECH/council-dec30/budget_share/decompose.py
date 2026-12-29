"""Rebuild the prior EFW comparisons, then separate budget size from the education share."""
import csv, os
from collections import Counter,defaultdict
from decimal import Decimal as D,getcontext
from hashlib import sha256
from pathlib import Path
for key in ['MKL_NUM_THREADS','OPENBLAS_NUM_THREADS','OMP_NUM_THREADS','VECLIB_MAXIMUM_THREADS']:
    os.environ[key]='1'
import numpy as np
getcontext().prec=48
root=Path(__file__).resolve().parent
def verify(relative,h):
    file=root/relative
    assert sha256(file.read_bytes()).hexdigest()==h
    return file
verify('PLAN.md','4255cd817cd0e975b96b08e9e994f61a89bb9a2256b56b42c40551e3e936816d')
def read(name,h):
    with verify(name,h).open() as f:return list(csv.DictReader(f))
def save(name,rows):
    assert rows
    with (root/name).open('w',newline='') as f:
        w=csv.DictWriter(f,fieldnames=rows[0].keys(),lineterminator='\n')
        w.writeheader()
        for r in rows:
            w.writerow({k:format(x,'.14g') if isinstance(x,D) else round(x,9) if type(x)==float else x for k,x in r.items()})
inputs=read('../growth/input.csv','b444869c6d0f9ad64baeb001dcd60d433c07c90ca10b70a17d7b191fc602e499')
old=read('../growth/results/windows.csv','a680be24912638d149a0684c13c1da26445ac6661f4ffc8c00e0f5ba572104c4')
original={(r['code'],int(r['start']),r['price'],r['sector']):r for r in old if r['flagged']=='False' and r['price'] in ('wdi','weo')}
raw={(r['code'],int(r['year'])):{k:(D(v) if v else None) for k,v in r.items() if k not in ('code','year')} for r in inputs}
assert len(raw)==len(inputs)
prices={'wdi':'deflator_wdi','weo':'NGDP_D'}
fields=['b_educ','b_educ_foreign','b_total_expend','b_total_expend_foreign']
def sign(x):return 'flat' if abs(x)<D('0.0001') else ('gain' if x>0 else 'fall')
def old_sign(x):return {1:'gain',-1:'fall',0:'flat'}[int(x)]
def endpoints(rs,key):
    return [[r[f]*100/r[key] for f in fields] for r in (rs[0],rs[-1])]
coverage=[];clean=[];matched=set()
for c in sorted(set(c for c,y in raw)):
    for t in range(2009,2020):
        rs=[raw.get((c,y)) for y in range(t,t+4)]
        gaps=[str(t+i) for i,r in enumerate(rs) if not r]
        for p,key in prices.items():
            q=dict(code=c,start=t,end=t+3,price=p,missing=' '.join(gaps),reason='',subnational_change='')
            coverage.append(q)
            if c=='STP':q['reason']='STP';continue
            if gaps:q['reason']='missing';continue
            shares=[r['b_total_expend']/r['gdp_current_lcu_wdi'] for r in rs]
            if any(not D('.5')<=v/u<=2 for u,v in zip(shares,shares[1:])):
                q['reason']='break';continue
            if any((r[key] or 0)<=0 for r in rs):q['reason']='price';continue
            q['subnational_change']=int(len({r['b_subnat_spend_educ'] is None for r in rs})>1)
            vals=endpoints(rs,key)
            for j,sector in [(0,'education'),(2,'government')]:
                oldkey=c,t,p,sector
                r=original[oldkey]
                a,b=vals
                for tag,x in {'T0':a[j],'T1':b[j],'F0':a[j+1],'F1':b[j+1]}.items():
                    assert abs(D(r[tag])-x)<=max(D(1),abs(x))*D('1e-10')
                for label,delta in [('t_sign',b[j]-a[j]),('f_sign',b[j+1]-a[j+1]),
                                    ('r_sign',b[j]-b[j+1]-a[j]+a[j+1])]:
                    assert sign(100*delta/a[j])==old_sign(r[label]),oldkey
                matched.add(oldkey)
            bad=False
            for r in rs:
                T,F,G,H=[r[f] for f in fields]
                if not (0<T<=G and 0<=F<=H<G and 0<=T-F<=G-H):bad=True
            q['reason']='nesting' if bad else 'eligible'
            if not bad:clean.append((q,vals))
assert matched==set(original)
before=[r for (c,t,p,k),r in original.items() if p=='wdi' and k=='education']
assert len(before)==347 and sum(x['f_sign']=='-1' for x in before)==164
assert sum(x['f_sign']=='-1' and x['t_sign']=='1' for x in before)==116
print('Original matched education and government sector records',len(matched),'WDI 116/164 in 347 reproduced')
save('coverage.csv',coverage)
print('Original frame',Counter((r['price'],r['reason']) for r in coverage))
out=[]
last={}
for q,((T0,F0,G0,H0),(T1,F1,G1,H1)) in clean:
    E0,E1=T0-F0,T1-F1
    B0,B1=G0-H0,G1-H1
    O0,O1=B0-E0,B1-E1
    s0,s1=E0/B0,E1/B1
    units=100/T0
    f=(F1-F0)*units
    x=(T1-T0)*units
    size=s0*(B1-B0)*units
    share=(s1-s0)*B1*units
    fixed=f+size
    assert abs(x-fixed-share)<D('1e-26')
    other=f+E0*(O1-O0)/O0*units if O0>0 else None
    if other is not None:assert abs((x-other)*(1-s0)-share)<D('1e-26')
    k=q['code'],q['price']
    keep=int(q['start']>last.get(k,0))
    if keep:last[k]=q['end']
    small=int(min(B0/G0,B1/G1,O0/B0,O1/B1)<D('.05'))
    a=sign(other) if other is not None else 'unknown'
    out.append(dict(code=q['code'],start=q['start'],end=q['end'],price=q['price'],
        subnational_change=q['subnational_change'],small=small,disjoint=keep,material=int(abs(f)>=1),
        T0=T0,T1=T1,F0=F0,F1=F1,G0=G0,G1=G1,H0=H0,H1=H1,B0=B0,B1=B1,E0=E0,E1=E1,O0=O0,O1=O1,
        share0_pct=100*s0,share1_pct=100*s1,all0_pct=100*T0/G0,all1_pct=100*T1/G1,
        foreign_pp=f,size_pp=size,share_pp=share,actual_pp=x,fixed_pp=fixed,other_pp=other,
        foreign=sign(f),actual=sign(x),fixed=sign(fixed),other=a,
        gap=sign(share),total_share=sign((T1-T0*G1/G0)*units),
        disagree=(int(a!=sign(fixed)) if other is not None else '')))
save('periods.csv',out)
wdi=[r for r in out if r['price']=='wdi']
weo={(r['code'],r['start']):r for r in out if r['price']=='weo'}
def key(r):return r['code'],r['start']
common=[r for r in wdi if key(r) in weo]
fields=['foreign','actual','fixed','other','gap','total_share']
sensitivity=[]
for r in common:
    d=dict(code=r['code'],start=r['start'])
    for name in fields:
        v=weo[key(r)][name]
        d[name+'_wdi']=r[name]
        d[name+'_imf']=v
        d[name+'_change']=int(r[name]!=v)
    sensitivity.append(d)
save('prices.csv',sensitivity)
print('Price pairs',len(common),[(f,sum(d[f+'_change'] for d in sensitivity)) for f in fields])
def controls(r):return not (r['subnational_change'] or r['small'])
samples={'WDI':wdi,'perimeter':[r for r in wdi if controls(r)],
         'pre2020':[r for r in wdi if r['end']<2020],'material':[r for r in wdi if r['material']],
         'disjoint':[r for r in wdi if r['disjoint']],'WDI_common':common,
         'IMF_common':[weo[key(r)] for r in common]}
def ids(rows):return len(set(r['code'] for r in rows))
def counts(rows,name):
    return {name+'_'+s:sum(r[name]==s for r in rows) for s in ['fall','flat','gain','unknown']}
sums=[];weighted=[];cross=[];country=[]
for sample,rows in samples.items():
    print(sample,len(rows),ids(rows),'small',sum(r['small'] for r in rows),'perimeter changes',sum(r['subnational_change'] for r in rows))
    for foreign in ('fall','gain','flat'):
        vals=[r for r in rows if r['foreign']==foreign]
        for actual in ('gain','flat','fall'):
            cases=[r for r in vals if r['actual']==actual]
            k=dict(sample=sample,foreign=foreign,actual=actual)
            sums.append(dict(**k,n=len(cases),systems=ids(cases),**counts(cases,'fixed'),**counts(cases,'other'),
                 disagreement=sum(r['disagree'] or 0 for r in cases),**counts(cases,'gap'),**counts(cases,'total_share')))
            for fixed in ('gain','fall','flat'):
                part=[r for r in cases if r['fixed']==fixed]
                cross.append(dict(**k,fixed=fixed,n=len(part),systems=ids(part),**counts(part,'other'),
                                  **counts(part,'gap'),**counts(part,'total_share')))
            if (foreign,actual) not in [('fall','gain'),('gain','fall')] or not cases:continue
            groups=defaultdict(list)
            for r in cases:groups[r['code']].append(r)
            for c in sorted(groups):
                country.append(dict(**k,code=c,n=len(groups[c]),**counts(groups[c],'fixed')))
            for s in ['fall','flat','gain']:
                values=np.array([sum(r['fixed']==s for r in groups[c])/len(groups[c]) for c in sorted(groups)])
                estimate=float(values.mean())
                m=len(values)
                lo=hi=low=high=''
                if m>=12:
                    indices=np.random.default_rng(303912).integers(m,size=(19999,m))
                    lo,hi=map(float,np.quantile(values[indices].mean(1),[.025,.975]))
                    omission=(values.sum()-values)/(m-1)
                    low,high=float(omission.min()),float(omission.max())
                weighted.append(dict(**k,fixed=s,n=len(cases),systems=m,equal_mean=estimate,
                                     lo=lo,hi=hi,omit_min=low,omit_max=high))
save('summary.csv',sums)
save('compared.csv',cross)
save('system_counts.csv',country)
save('weighted.csv',weighted)
