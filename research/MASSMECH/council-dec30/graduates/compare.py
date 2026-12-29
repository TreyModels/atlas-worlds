"""Calculate assignment-free timing comparisons on public Eurostat counts."""
from pathlib import Path
import os,csv,sys,collections
from hashlib import sha256
for k in ('OPENBLAS_NUM_THREADS','VECLIB_MAXIMUM_THREADS','OMP_NUM_THREADS','MKL_NUM_THREADS'):
    os.environ[k]='1'
import numpy as np
# Local coverage.py is part of this package.
from coverage import get,G,T,ROOT
assert sha256((ROOT/'PLAN.md').read_bytes()).hexdigest()=='c440eb928931d01575e203ac6c78294bf921183a6c28495f3516008555d645f9'
def save(name,rows):
    with (ROOT/name).open('w',newline='') as f:
        wr=csv.DictWriter(f,fieldnames=rows[0].keys(),lineterminator='\n')
        wr.writeheader()
        for r in rows:
            wr.writerow({k:round(x,10) if type(x)==float else x for k,x in r.items()})
a,b,codes=get()
staff=['under30','all_ages']
periods={'before':-2,'same':0,'after':2}
def sign(x):return (x>0)-(x<0)
def concord(x,y):return int(x*y>0)
coverage=[];panel=[]
for c in codes:
    for t in range(2017,2023):
        reasons=[]
        row=dict(code=c,t=t)
        def value(data,j,k):
            v,s=data.get((c,t+j,k),(None,''))
            if v is None or s or (v<0 or (k=='TOTAL' and v<=0)):
                reasons.append(str(t+j)+'/'+k+'/'+(s if s else 'absent' if v is None else 'range'))
            return v
        for j in [0,1]:
            for k in G:row[f'{k}_{j}']=value(a,j,k)
        for j in range(-2,4):
            for k in T:row[f'staff_{k}_{j}']=value(b,j,k)
        if not reasons:
            for j in [0,1]:
                if row[f'F0113_{j}']>row[f'F01_{j}'] or row[f'F01_{j}']+row[f'F09_{j}']>row[f'TOTAL_{j}']:
                    reasons.append('field_totals')
            for j in range(-2,4):
                if row[f'staff_Y_LT25_{j}']+row[f'staff_Y25-29_{j}']>row[f'staff_TOTAL_{j}']:reasons.append('age_totals')
        coverage.append(dict(code=c,t=t,eligible=int(not reasons),reasons=' '.join(reasons)))
        if reasons:continue
        flag=False;reported=0
        for i in range(-2,4):
            v,s=b.get((c,t+i,'UNK'),(None,''))
            row['UNK_'+str(i)]=v
            row['UNK_status_'+str(i)]=s
            if v is not None:
                reported+=1
                if v>0:flag=True
        row['unknown_reported']=reported
        row['unknown_positive']=int(flag)
        panel.append(row)
save('eligibility.csv',coverage)
print('Coverage',len(coverage),len(panel),len(set(r['code'] for r in panel)))
print('Unknown positive and number reported',sorted(collections.Counter((r['unknown_positive'],r['unknown_reported']) for r in panel).items()))
if len(set(r['code'] for r in panel))<20:sys.exit('Stop at coverage')
save('counts.csv',panel)
def amt(r,i,age):
    if age=='under30':return r['staff_Y_LT25_'+str(i)]+r['staff_Y25-29_'+str(i)]
    return r['staff_TOTAL_'+str(i)]
cases=[];detail=[]
for r in panel:
    d=dict(code=r['code'],t=r['t'],unknown_positive=r['unknown_positive'])
    for k in G:d[k]=r[k+'_1']-r[k+'_0']
    d['opposed']=int(d['F0113']*d['F09']<0)
    for age in staff:
        for when,j in periods.items():
            d[age+'_'+when]=amt(r,j+1,age)-amt(r,j,age)
        for k in G:
            z=dict(code=d['code'],t=d['t'],group=age,field=k,graduate_change=d[k],graduate_sign=sign(d[k]))
            for when in periods:
                y=d[age+'_'+when]
                z[when+'_change']=y
                z[when+'_sign']=sign(y)
                z[when+'_match']=concord(d[k],y)
            z['after_minus_before']=z['after_match']-z['before_match']
            d[age+'_'+k]=z['after_minus_before']
            detail.append(z)
        d[age+'_extra']=d[age+'_F0113']-d[age+'_F09']
    cases.append(d)
save('directions.csv',detail)
save('cases.csv',cases)
tabs=[]
for age in staff:
    for k in G:
        part=[r for r in detail if r['group']==age and r['field']==k]
        for when in periods:
            for s in (-1,0,1):
                for u in (-1,0,1):
                    x=[v for v in part if v['graduate_sign']==s and v[when+'_sign']==u]
                    tabs.append(dict(group=age,field=k,period=when,graduate_sign=s,teacher_sign=u,n=len(x),systems=len(set(v['code'] for v in x)),agree=concord(s,u)))
save('cross.csv',tabs)
def systems(rows):return sorted({r['code'] for r in rows})
def each(rows,func):
    return np.array([np.mean([func(r) for r in rows if r['code']==c]) for c in systems(rows)])
allcodes=systems(cases)
earliest=[next(r for r in cases if r['code']==c) for c in allcodes]
samples={'all':cases,'earliest':earliest,'no_positive_unknown':[r for r in cases if not r['unknown_positive']],
         'opposed':[r for r in cases if r['opposed']]}
for t in range(2017,2023):
    samples[f'exclude_{t}']=[r for r in cases if r['t']!=t]
    samples[f'only_{t}']=[r for r in cases if r['t']==t]
for c in allcodes:samples['exclude_'+c]=[r for r in cases if r['code']!=c]
index=np.random.default_rng(303966).integers(len(allcodes),size=(19999,len(allcodes)))
summary=[]
for sample,part in samples.items():
    for age in staff:
        for k in [*G,'extra']:
            weights=each(part,lambda x:x[age+'_'+k])
            row=dict(sample=sample,group=age,field=k,n=len(part),systems=len(weights))
            for when in periods:
                if k!='extra':fn=lambda x:concord(x[k],x[age+'_'+when])
                else:fn=lambda x:concord(x['F0113'],x[age+'_'+when])-concord(x['F09'],x[age+'_'+when])
                row[when]=float(each(part,fn).mean()) if part else None
            row['difference']=float(weights.mean()) if part else None
            if part:assert abs(row['difference']-(row['after']-row['before']))<1e-12
            row['lower']=row['upper']=None
            if sample=='all' and age=='under30' and k in ['F0113','extra']:
                row['lower'],row['upper']=map(float,np.quantile(weights[index].mean(axis=1),[.0125,.9875]))
            summary.append(row)
save('summary.csv',summary)
for s in summary:
    if s['sample']=='all' or (s['sample'] in ('earliest','opposed','no_positive_unknown') and s['group']=='under30' and s['field'] in ('F0113','extra')):
        print(*[round(x,6) if type(x)==float else x for x in s.values()])
for field in ['F0113','extra']:
    for kind in ['anchor','country']:
        v=[s['difference'] for s in summary if s['field']==field and s['group']=='under30' and s['sample'].startswith('exclude_') and s['sample'][-1].isdigit()==(kind=='anchor')]
        print('Leave out',kind,field,min(v),max(v))
