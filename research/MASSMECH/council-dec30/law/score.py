"""Prespecified descriptive test of reported legal guarantees. See PLAN.md."""
import os
for key in ['OPENBLAS_NUM_THREADS','OMP_NUM_THREADS','MKL_NUM_THREADS','VECLIB_MAXIMUM_THREADS','NUMEXPR_NUM_THREADS']:
    os.environ[key]='1'
from collections import Counter, defaultdict
from statistics import fmean
import csv
import math
import numpy as np
from sources import args,law,auxiliaries

YEARS = {'early':(2004,2007),'before':(2010,2013),'after':(2016,2019),
         'late':(2021,2024),'short_before':(2010,2012),'short_after':(2016,2018)}

def avg(x):
    v=[k for k in x if k is not None]
    return fmean(v) if v else None

def write(out,name,rows):
    rows=list(rows)
    assert rows, name
    out.mkdir(exist_ok=True,parents=True)
    with (out/(name+'.csv')).open('w',newline='',encoding='utf-8') as f:
        w=csv.DictWriter(f,fieldnames=list(rows[0]),lineterminator='\n')
        w.writeheader()
        for row in rows:
            assert row.keys()==rows[0].keys(),(name,row.keys())
            w.writerow({k:format(x,'.11g') if isinstance(x,float) else x for k,x in row.items()})

def category(destination,confirm,threshold,reverse,start):
    if destination is None or confirm is None:
        return 'incomplete'
    if reverse:
        if destination<threshold:
            if confirm>=threshold: return 'temporary'
            return 'one_step' if destination==threshold-1 else 'jump'
        return 'unchanged' if destination==start else 'opposite'
    if destination>=threshold:
        if confirm<threshold: return 'temporary'
        return 'one_step' if destination==threshold else 'jump'
    if destination==start: return 'unchanged'
    return 'opposite' if destination<start else 'partial'

def cell(table,codes,period,threshold,distance=1,reverse=False):
    start=threshold if reverse else threshold-distance
    a,b=YEARS[period]
    events=defaultdict(list)
    categories=Counter()
    missing=0
    for c in sorted(codes):
        for y in range(a,b+1):
            base=table.get((c,y-1))
            if base is None: missing+=1
            if base!=start: continue
            result=category(table.get((c,y)),table.get((c,y+1)),threshold,reverse,start)
            categories[result]+=1
            events[c].append(None if result=='incomplete' else int(result in ['one_step','jump']))
    rates={c:avg(v) for c,v in events.items() if any(x is not None for x in v)}
    low=avg(avg(0 if x is None else x for x in v) for v in events.values())
    high=avg(avg(1 if x is None else x for x in v) for v in events.values())
    wins=categories['one_step']+categories['jump']
    n=sum(categories.values())-categories['incomplete']
    assert sum(sum(x for x in v if x is not None) for v in events.values())==wins
    row=dict(period=period,first=a,last=b,k=threshold,prior=start,
             all_systems=len(codes),missing_baseline_years=missing,
             known_at_risk=sum(categories.values()),at_risk_systems=len(events),
             incomplete=categories['incomplete'],eligible=n,systems=len(rates),
             sustained=wins,systems_sustained=sum(x>0 for x in rates.values()),
             at_boundary=categories['one_step'],past_boundary=categories['jump'],
             temporary=categories['temporary'],unchanged=categories['unchanged'],
             opposite=categories['opposite'],partial=categories['partial'],
             system_pct=100*avg(rates.values()) if rates else None,
             annual_pct=100*wins/n if n else None,
             lower_pct=100*low if low is not None else None,
             upper_pct=100*high if high is not None else None)
    assert n==sum(row[k] for k in ['sustained','temporary','unchanged','opposite','partial'])
    return row,rates

# Cell order is k-1 before/after, k before/after, k+1 before/after.
W=np.array([.5,-.5,-1.,1.,.5,-.5])
def dot(values):
    return sum(w*x for w,x in zip(W,values)) if None not in values else None

def contrast(label,values):
    diff=[b-a if None not in (a,b) else None for a,b in zip(values[::2],values[1::2])]
    return dict(check=label,low_before=values[0],low_after=values[1],mid_before=values[2],
                mid_after=values[3],high_before=values[4],high_after=values[5],
                D_low=diff[0],D_mid=diff[1],D_high=diff[2],contrast_pp=dot(values))

def resample(cells,rates):
    codes=sorted(set().union(*rates))
    means=np.array([[x.get(c,np.nan) for x in rates] for c in codes])
    rng=np.random.default_rng(301226)
    n=len(codes)
    values=[]
    # Group identical repeated draws only for the weighted sums.
    for first in range(0,9999,250):
        reps=min(9999-first,250)
        ids=rng.integers(0,n,(reps,n))
        weights=np.stack([np.bincount(ix,minlength=n) for ix in ids])
        den=weights@np.isfinite(means).astype(int)
        ok=(den>0).all(axis=1)
        values.extend(((weights[ok]@np.nan_to_num(means)/den[ok])@W*100).tolist())
    obs=dot([x['system_pct'] for x in cells])
    empty=9999-len(values)
    enough=min(x['systems_sustained'] for x in cells)>=5 and empty/9999<=.05
    lo=hi=p=None
    if enough:
        lo,hi=np.quantile(values,[.025,.975])
        p=(np.sum(np.abs(np.array(values)-obs)>=abs(obs))+1)/(len(values)+1)
    return dict(seed=301226,systems=n,replicates=9999,undefined=empty,
        minimum_winning_systems=min(x['systems_sustained'] for x in cells),
        report_interval=int(enough),lower95=lo,upper95=hi,centred_p=p)

def do_law(out,tables,codes,regions):
    comp=tables['comp']
    allcodes=codes['comp']
    tests=[('primary','comp',9,1,False,'before','after'),
           ('placebo','comp',9,1,False,'early','before'),
           ('short','comp',9,1,False,'short_before','short_after'),
           ('later','comp',9,1,False,'before','late'),
           ('distance_2','comp',9,2,False,'before','after'),
           ('distance_3','comp',9,3,False,'before','after'),
           ('reversal','comp',9,1,True,'before','after'),
           ('tuition_free','free',12,1,False,'before','after')]
    info=[]; compares=[]; vectors={}; byregion=[]; omissions=[]
    for label,series,k,d,reverse,b,a in tests:
        pairs=[cell(tables[series],codes[series],period,h,d,reverse)
               for h in [k-1,k,k+1] for period in [b,a]]
        cells,rates=zip(*pairs)
        info.extend(dict(check=label,series=series,**z) for z in cells)
        vectors[label]=[z['system_pct'] for z in cells]
        compares.append(contrast(label,vectors[label]))
        if label!='primary': continue
        write(out,'bootstrap',[resample(cells,rates)])
        compares.append(contrast('annual',[z['annual_pct'] for z in cells]))
        for side in ['lower','upper']:
            keys=[('lower_pct' if (w>0)==(side=='lower') else 'upper_pct') for w in W]
            compares.append(contrast('known_start_'+side,[z[key] for z,key in zip(cells,keys)]))
        keep=[set(t)&set(rates[i^1]) for i,t in enumerate(rates)]
        val=[avg(100*x[c] for c in sorted(group)) for x,group in zip(rates,keep)]
        compares.append(contrast('same_systems',val))
        write(out,'common_support',[dict(k=z['k'],period=z['period'],systems=len(group),
            system_pct=v) for z,group,v in zip(cells,keep,val)])
        reg={c:regions.get(c) or 'Unmapped' for c in allcodes}
        for name in sorted(set(reg.values())):
            subset=[c for c in allcodes if reg[c]==name]
            for z in cells:
                row,_=cell(comp,subset,z['period'],z['k'])
                byregion.append(dict(region=name,**row))
            omissions.append(contrast(name,[avg(100*rate for c,rate in r.items() if reg[c]!=name) for r in rates]))
    wide=[avg(v) if None not in v else None for v in zip(*(vectors[k] for k in ('primary','distance_2','distance_3')))]
    compares.append(contrast('distance_1_to_3',wide))
    write(out,'cells',info)
    write(out,'comparisons',compares)
    write(out,'regions',byregion)
    write(out,'omit_region',omissions)

def main():
    params=args()
    tables,codes,flags=law(params.archive)
    panel,structure,cons,regions=auxiliaries(params)
    write(params.out,'flags',[dict(series=k[0],magnitude=k[1],qualifier=k[2],
                                  included=int(k[3]),rows=v) for k,v in sorted(flags.items())])
    do_law(params.out,tables,codes,regions)
    from schools import do_schools
    do_schools(params.out,tables,codes['comp'],panel,structure,cons,regions,write)

if __name__=='__main__':
    main()
