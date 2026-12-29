"""Three adjacent intervals. All correlations use identical country dates on both sides."""
from growth import (ROOT,PANEL,PANEL_HASH,Path,checked,pd,np,MEASURES,STAGES,PRICES,
                    write,draws,interval,defaultdict,lru_cache,argparse,ROUNDS)

def school_data(panel,histories):
    checked(panel,PANEL_HASH)
    cols=['code','year','stage',*MEASURES,'age_flag','roll_flag','staff_flag']
    panel=pd.read_csv(panel,usecols=cols)
    data={(x.code,x.year,x.stage):x for x in panel.itertuples()}
    assert len(data)==len(panel)
    schools=[]
    for c,s in histories:
        for stage in STAGES:
            years=[data[c,y,stage] for y in range(s,s+10)]
            for measure in MEASURES:
                vals=np.array([getattr(r,measure) for r in years])
                valid=np.isfinite(vals) & (vals>0)
                fields=['roll_flag','age_flag'] if measure=='ratio' else [measure+'_flag']
                flags={i for i,r in enumerate(years) if any(pd.notna(getattr(r,k)) for k in fields)}
                row=dict(code=c,start=s,end=s+9,stage=stage,measure=measure,
                    gaps=' '.join(str(s+i) for i in np.flatnonzero(~valid)),
                    flagged_years=' '.join(str(s+i) for i in sorted(flags)),
                    complete=valid.all(),endpoints=valid[::3].all())
                row.update({'v'+str(i):vals[i] for i in range(0,10,3)})
                for k,i in [('prior',0),('later',6)]:
                    if not (valid[i] and valid[i+3]): row[k]=np.nan
                    elif measure=='ratio': row[k]=vals[i+3]-vals[i]
                    else: row[k]=100*np.log(vals[i+3]/vals[i])
                schools.append(row)
    return pd.DataFrame(schools)

def sequences(w):
    idx={(x.code,x.start,x.price,x.sector):x for x in w.itertuples()}
    rows=[]
    for (c,s,p,b),left in sorted(idx.items()):
        mid=idx.get((c,s+3,p,b))
        right=idx.get((c,s+6,p,b))
        if not (mid and right): continue
        triple=[left,mid,right]
        assert left.T1==mid.T0 and mid.T1==right.T0
        row=dict(code=c,start=s,end=s+9,sector=b,price=p,
                 flagged=any(x.flagged for x in triple),weo_complete=all(x.weo_complete for x in triple),
                 base=mid.T0)
        for tag,x in zip(('prior','middle','later'),triple):
            row[tag+'_foreign']=100*(x.F1-x.F0)/mid.T0
            row[tag+'_residual']=100*(x.R1-x.R0)/mid.T0
        rows.append(row)
    return pd.DataFrame(rows)

@lru_cache(maxsize=18)
def multiplicity(n):
    index=draws(n)+n*np.arange(ROUNDS)[:,None]
    return np.bincount(index.ravel(),minlength=ROUNDS*n).reshape(ROUNDS,n)/n

def corrs(x,y,z):
    n=len(x)
    # Centre before forming second moments. Suppress constant and degenerate pairs.
    a=np.column_stack([x,y,z])
    a=a-a.mean(0)
    scale=a.std(0)
    a=a/np.where(scale==0,1,scale)
    before,after=[np.mean(a[:,0]*a[:,j]) if scale[0]*scale[j]>0 else np.nan for j in (1,2)]
    row={'prior_r':before,'later_r':after,'difference_r':after-before}
    if n<12: return row
    m=multiplicity(n)
    avg=m@a
    var=m@(a*a)-avg*avg
    cov=m@(a[:,[0]]*a[:,1:])-avg[:,[0]]*avg[:,1:]
    ok=(var[:,[0]]>1e-12)&(var[:,1:]>1e-12)
    den=np.sqrt(np.maximum(0,var[:,[0]]*var[:,1:]))
    r=np.divide(cov,den,out=np.full_like(cov,np.nan),where=ok)
    for key,u in [('prior',r[:,0]),('later',r[:,1]),('difference',r[:,1]-r[:,0])]:
        row[key+'_r_lo'],row[key+'_r_hi']=interval(u)
        row[key+'_draws']=np.isfinite(u).sum()
    return row

def contrast(key,rows):
    # rows are sorted by code and year. Reduce the entire history of each country together.
    agg=defaultdict(list)
    for code,year,x,y,z in rows: agg[code].append([x,y,z])
    n=len(agg)
    row=dict(**key,windows=len(rows),systems=n,small=n<12)
    if n:
        x,y,z=np.array([np.mean(v,axis=0) for v in agg.values()]).T
        row.update(middle_mean=x.mean(),prior_mean=y.mean(),later_mean=z.mean())
        if n>=2: row.update(corrs(x,y,z))
    return row

def timing(seq,school):
    valid={(x.code,x.start,x.stage,x.measure):x for x in school.itertuples()}
    dates={(r.code,r.start) for r in seq.itertuples()}
    levels={(c,s,k):all(valid[c,s,l,k].endpoints for l in STAGES) for c,s in dates for k in MEASURES}
    joint={(c,s):all(levels[c,s,k] for k in MEASURES) for c,s in dates}
    out=[]
    for (sector,price),group in seq.groupby(['sector','price']):
        for predictor in ('foreign','residual'):
            other='residual' if predictor=='foreign' else 'foreign'
            if predictor=='foreign':
                tests=[('all',other,'accounts')]+[(l,k,b) for l in STAGES for k in MEASURES
                         for b in ('level','four_levels','joint','annual')]
            else:
                tests=[('all',other,'accounts')]
            for level,outcome,support in tests:
                samples=defaultdict(list)
                last={}
                for v in group.itertuples(index=False):
                    c,s=v.code,v.start
                    middle=getattr(v,'middle_'+predictor)
                    if level=='all':
                        prior,later=getattr(v,'prior_'+other),getattr(v,'later_'+other)
                    else:
                        o=valid[c,s,level,outcome]
                        if not o.endpoints: continue
                        if support=='annual' and not o.complete: continue
                        if support=='four_levels' and not levels[c,s,outcome]: continue
                        if support=='joint' and not joint[c,s]: continue
                        prior,later=o.prior,o.later
                    record=(c,s,middle,prior,later)
                    samples['all'].append(record)
                    if v.flagged: continue
                    samples['primary'].append(record)
                    if s>=last.get(c,0):
                        samples['disjoint'].append(record)
                        last[c]=v.end
                    if v.end<2020: samples['pre2020'].append(record)
                    if v.weo_complete: samples['weo_common'].append(record)
                memo={}
                for sample in ('primary','all','disjoint','pre2020','weo_common'):
                    values=tuple(samples[sample])
                    key=dict(sector=sector,price=price,predictor=predictor,level=level,
                             outcome=outcome,support=support,sample=sample)
                    if values not in memo: memo[values]=contrast({},values)
                    out.append(dict(**key,**memo[values]))
    return out

def run(w,panel,out):
    seq=sequences(w)
    school=school_data(panel,sorted(set(zip(seq.code,seq.start))))
    write(seq,out/'sequences.csv')
    write(school,out/'school_changes.csv')
    write(timing(seq,school),out/'timing.csv')

if __name__=='__main__':
    from growth import build
    parser=argparse.ArgumentParser()
    parser.add_argument('--panel',type=Path,default=PANEL)
    parser.add_argument('--out',type=Path,default=ROOT/'results')
    args=parser.parse_args()
    windows,_=build(args.out)
    run(windows,args.panel,args.out)
