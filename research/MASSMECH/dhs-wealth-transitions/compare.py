"""Frozen cross-country comparisons from published wave aggregates. No microdata access."""
import csv
import hashlib
from pathlib import Path
from math import hypot, isfinite
from collections import defaultdict
import numpy as np
from scipy.stats import fisher_exact, norm, t

ROOT = Path(__file__).resolve().parent
PAIRS = [('primary','secondary'), ('secondary','higher')]
AGES = ['25-34','30-39']
DISCOVERY = 'PHL'
MODES = ['endpoints','common_three','matched_for_conditional','conditional','ten_years',
         'interior','five_points','consecutive','forward','reverse','forward_disjoint','reverse_disjoint']
CELLS = ['both','narrow_only','widen_only','neither']
CRIT95 = norm.ppf(.975)
CRITPAIR = norm.ppf(.9875)
B=10000
SEED=29122026

def check_protocol():
    assert hashlib.sha256((ROOT/'protocol.md').read_bytes()).hexdigest()==(ROOT/'protocol.sha256').read_text().split()[0]

def write(name,rows):
    if not rows: raise ValueError(name+' would be empty')
    with (ROOT/name).open('w',encoding='utf-8') as f:
        writer=csv.DictWriter(f,fieldnames=list(rows[0]),lineterminator='\n')
        writer.writeheader()
        for r in rows:
            writer.writerow({k:('' if not isfinite(v) else f'{v:.7f}') if isinstance(v,(float,np.floating)) else v for k,v in r.items()})

def load():
    records=defaultdict(lambda:defaultdict(dict))
    names={}
    with (ROOT/'surveys.csv').open(encoding='utf-8') as f:
        for r in csv.DictReader(f):
            iso=r['iso3']
            names[iso]=r['country']
            if r['age'] not in AGES:continue
            try:
                row={k:float(r[k]) for k in ('gap','se','bottom','top')}
            except ValueError:continue
            if not all(isfinite(v) for v in row.values()):continue
            assert 0 <= row['top'] <= 100.00001 and 0 <= row['bottom'] <= 100.00001
            assert abs(row['top']-row['bottom']-row['gap'])<.0001
            assert row['se']>=0
            wave=(int(r['year']),r['survey'])
            group=records[iso,r['age']][wave]
            assert r['metric'] not in group
            group[r['metric']]=row
    return names,records

def selected(waves,required):
    seen=set()
    out=[]
    for key in sorted(waves):
        if key[0] in seen or not set(required).issubset(waves[key]):continue
        seen.add(key[0])
        out.append(key)
    return out

def fourcell(x,y,threshold=0):
    narrower = x<0 if threshold==0 else x<=-threshold
    wider = y>0 if threshold==0 else y>=threshold
    return CELLS[(0 if narrower else 2)+(0 if wider else 1)]

def change(a,b):
    x=b['gap']-a['gap']
    se=hypot(a['se'],b['se'])
    return x,se

def describe(row,prefix,waves,keys,metric):
    start,finish=keys
    a,b=waves[start][metric],waves[finish][metric]
    x,se=change(a,b)
    if row['age']=='mixed': x=round(x,6)
    measurements=dict(metric=metric,start=start[1],end=finish[1],first=start[0],last=finish[0],years=finish[0]-start[0],
                      top_start=a['top'],top_end=b['top'],bottom_start=a['bottom'],bottom_end=b['bottom'],
                      gap_start=a['gap'],gap_end=b['gap'],change=x,se=se,
                      lo95=x-CRIT95*se,hi95=x+CRIT95*se,lo_joint=x-CRITPAIR*se,hi_joint=x+CRITPAIR*se)
    row.update({prefix+'_'+k:v for k,v in measurements.items()})
    return x,se

def classify(x,y,sx,sy,cut):
    # A direction is established only when the full interval clears the cut.
    if not isfinite(sx) or not isfinite(sy):return 'not available'
    if abs(x+cut)<=CRITPAIR*sx or abs(y-cut)<=CRITPAIR*sy:return 'unresolved'
    return fourcell(x,y,cut)

def comparisons(names,records,ages=AGES):
    rows=[]; coverage=[]
    for age in ages:
        for low,up in PAIRS:
            pair=low+'_'+up
            cond=up+'_given_'+low
            for iso,country in sorted(names.items()):
                w=records[iso,age]
                s=selected(w,[low,up])
                c=selected(w,['primary','secondary','higher'])
                same_cond=len(s)>1 and all(cond in w[k] for k in (s[0],s[-1]))
                group='discovery' if iso==DISCOVERY else 'comparison'
                coverage.append(dict(iso3=iso,country=country,group=group,age=age,pair=pair,
                    valid_waves=len(s),periods='|'.join(k[1] for k in s),
                    common_waves=len(c),same_conditional=int(same_cond),
                    status='included' if len(s)>=2 else 'fewer than two comparable waves'))
                def add(mode,L,U,metric=up):
                    r=dict(iso3=iso,country=country,group=group,age=age,pair=pair,analysis=mode)
                    x,sx=describe(r,'lower',w,L,low)
                    y,sy=describe(r,'upper',w,U,metric)
                    cut=5 if mode=='five_points' else 0
                    r.update(cell=fourcell(x,y,cut),joint=classify(x,y,sx,sy,cut),
                             lower_bottom_gain=int(r['lower_bottom_end']>r['lower_bottom_start']),
                             lower_top_gain=int(r['lower_top_end']>r['lower_top_start']),
                             upper_bottom_gain=int(r['upper_bottom_end']>r['upper_bottom_start']),
                             upper_top_gain=int(r['upper_top_end']>r['upper_top_start']))
                    rows.append(r)
                if len(s)<2: continue
                ends=(s[0],s[-1])
                add('endpoints',ends,ends)
                if len(c)>=2:
                    same=(c[0],c[-1])
                    add('common_three',same,same)
                if same_cond:
                    add('matched_for_conditional',ends,ends)
                    add('conditional',ends,ends,cond)
                if ends[1][0]-ends[0][0]>=10:add('ten_years',ends,ends)
                if all(5<=w[s[0]][m][g]<=95 for m in (low,up) for g in ('bottom','top')):add('interior',ends,ends)
                add('five_points',ends,ends)
                for i in range(len(s)-1):
                    early=s[i:i+2]
                    add('consecutive',early,early)
                    if i+2<len(s):
                        late=s[i+1:i+3]
                        add('forward',early,late)
                        add('reverse',late,early)
                    if i+3<len(s):
                        late=s[i+2:i+4]
                        add('forward_disjoint',early,late)
                        add('reverse_disjoint',late,early)
    return rows,coverage

def fractions(counts):
    x,y,z,w=counts.T
    with np.errstate(invalid='ignore',divide='ignore'):
        a=x/(x+y)*100
        b=z/(z+w)*100
        return a,b,a-b

def percentile(v):
    v=v[np.isfinite(v)]
    if len(v)<2:return np.nan,np.nan,len(v)
    return *np.percentile(v,[2.5,97.5]),len(v)

def weighted_rank(values,weights):
    _,groups=np.unique(values,return_inverse=True)
    mass=np.bincount(groups,weights=weights)
    return (mass.cumsum()-mass/2)[groups]

def rank_corr(x,y,weights):
    if len(np.unique(x))<2 or len(np.unique(y))<2:return np.nan
    a=weighted_rank(x,weights)
    b=weighted_rank(y,weights)
    a-=np.average(a,weights=weights)
    b-=np.average(b,weights=weights)
    return np.dot(a*weights,b)/np.sqrt(np.dot(a*weights,a)*np.dot(b*weights,b))

def summarize(age,pair,mode,rr,rng):
    n=len(rr)
    countries=sorted({r['iso3'] for r in rr})
    k=len(countries)
    x=np.array([r['lower_change'] for r in rr])
    y=np.array([r['upper_change'] for r in rr])
    counts=np.zeros((k,4),dtype=int)
    for r in rr:counts[countries.index(r['iso3']),CELLS.index(r['cell'])]+=1
    raw=counts.sum(axis=0)
    per=counts/counts.sum(axis=1)[:,None]
    weighted=per.sum(axis=0)
    a,b,diff=fractions(weighted)
    weights=np.array([1/counts[countries.index(r['iso3'])].sum() for r in rr])
    if k>=2:
        draws=rng.multinomial(k,np.full(k,1/k),size=B)@per
        boots=fractions(draws)
        low,high,valid=percentile(boots[2])
        la,ha,na=percentile(boots[0]); lb,hb,nb=percentile(boots[1])
        loo=fractions(weighted-per)[2]
        loo=loo[np.isfinite(loo)]
    else:
        low=high=la=ha=lb=hb=np.nan
        valid=na=nb=0
        loo=[]
    f=np.nan
    if mode=='endpoints' and age=='25-34' and k:
        assert n==k
        if all((raw.reshape(2,2).sum(axis=j)>0).all() for j in (0,1)):
            f=float(fisher_exact(raw.reshape(2,2),alternative='two-sided').pvalue)
    return dict(age=age,pair=pair,analysis=mode,countries=k,windows=n,**dict(zip(CELLS,raw)),
                **{'weighted_'+key:m for key,m in zip(CELLS,weighted)},
                pct_widen_if_narrow=a,pct_widen_if_other=b,difference_pp=diff,
                difference_lo=low,difference_hi=high,valid_boot=valid,
                if_narrow_lo=la,if_narrow_hi=ha,valid_narrow=na,if_other_lo=lb,if_other_hi=hb,valid_other=nb,
                loo_min=min(loo,default=np.nan),loo_max=max(loo,default=np.nan),valid_loo=len(loo),
                spearman=rank_corr(-x,y,weights),fisher_p=f,holm_p=np.nan,
                lower_ties=sum(x==0),upper_ties=sum(y==0),
                bottom_gained=sum(r['lower_bottom_gain'] for r in rr),
                both_with_bottom_gain=sum(r['cell']=='both' and r['lower_bottom_gain'] for r in rr),
                **{'joint_'+v:sum(r['joint']==v for r in rr) for v in [*CELLS,'unresolved']},
                inferential_warning='no windows' if not k else 'tiny country set' if k<10 else
                'sparse comparator or many undefined resamples' if valid<.9*B or min(weighted[:2].sum(),weighted[2:].sum())<5 else '')

def regressions(pair,age,rows):
    for annual in [0,1]:
        for adjusted in [0,1]:
            result=dict(pair=pair,age=age,annual=annual,adjusted=adjusted,n=len(rows),
                        slope=np.nan,se_hc3=np.nan,lo=np.nan,hi=np.nan,status='fewer than 20 countries')
            if len(rows)>=20:
                design=[]; outcome=[]
                for r in rows:
                    years=r['lower_years']; divisor=years if annual else 1
                    z=[1,-r['lower_change']/divisor]
                    if adjusted:
                        z.extend(r[level+'_'+grp+'_start'] for level in ('lower','upper') for grp in ('top','bottom'))
                        z.append(years)
                    design.append(z)
                    outcome.append(r['upper_change']/divisor)
                X=np.asarray(design); y=np.asarray(outcome)
                if np.linalg.matrix_rank(X)<X.shape[1]:
                    result['status']='collinear'
                else:
                    inverse=np.linalg.pinv(X)
                    beta=inverse@y
                    h=(X*inverse.T).sum(axis=1)
                    if h.max()>=1-1e-10:result['status']='unit leverage'
                    else:
                        se=np.linalg.norm(inverse[1]*(y-X@beta)/(1-h))
                        width=t.ppf(.975,len(y)-X.shape[1])*se
                        result.update(slope=beta[1],se_hc3=se,lo=beta[1]-width,hi=beta[1]+width,status='ok')
            yield result

def main():
    check_protocol()
    names,records=load()
    rows,coverage=comparisons(names,records)
    write('coverage.csv',coverage)
    write('windows.csv',rows)
    write('endpoints.csv',[r for r in rows if r['analysis']=='endpoints'])
    rng=np.random.default_rng(SEED)
    summaries=[]; models=[]
    for age in AGES:
        for a,b in PAIRS:
            pair=a+'_'+b
            for mode in MODES:
                chosen=[r for r in rows if r['group']=='comparison' and r['analysis']==mode and r['age']==age and r['pair']==pair]
                summaries.append(summarize(age,pair,mode,chosen,rng))
                if mode=='endpoints':models.extend(regressions(pair,age,chosen))
    ordered=sorted([r for r in summaries if isfinite(r['fisher_p'])],key=lambda r:r['fisher_p'])
    largest=0
    for idx,r in enumerate(ordered):
        largest=max(largest,min(1.,(2-idx)*r['fisher_p']))
        r['holm_p']=largest
    write('summary.csv',summaries)
    write('models.csv',models)
    print('Computed',len(rows),'windows including repetitions across checks.',len(names),'countries in survey estimates.')
if __name__=='__main__':main()
