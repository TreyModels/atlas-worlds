"""Post-inspection diagnostics. Operates on public WIDE indicators and country counts only."""
from collections import Counter
from math import comb
import numpy as np
import pandas as pd
from scipy.stats import beta
from compare import ROOT

def interval(k,n,alpha=.025):
    # Exact 97.5% two-sided binomial interval, for 95% simultaneous coverage of two rates.
    if n==0:return (np.nan,np.nan)
    lo=beta.ppf(alpha/2,k,n-k+1) if k else 0.
    hi=beta.ppf(1-alpha/2,k+1,n-k) if k<n else 1.
    return lo*100,hi*100

def gap_intervals():
    rows=[]
    for file,source in [('summary.csv','local'),('sequence_summary.csv','WIDE')]:
        summaries=pd.read_csv(ROOT/file)
        for r in summaries[summaries.analysis.eq('endpoints')].itertuples():
            a,b=interval(r.both,r.both+r.narrow_only)
            c,d=interval(r.widen_only,r.widen_only+r.neither)
            rows.append(dict(source=source,age=r.age,pair=r.pair,
                        n_narrow=r.both+r.narrow_only,n_other=r.widen_only+r.neither,
                        if_narrow=r.pct_widen_if_narrow,narrow_lo=a,narrow_hi=b,
                        if_other=r.pct_widen_if_other,other_lo=c,other_hi=d,
                        difference_pp=r.difference_pp,conservative_lo=a-d,conservative_hi=b-c))
    pd.DataFrame(rows).to_csv(ROOT/'rate_bounds.csv',index=False,float_format='%.6f')

def order():
    raw=pd.read_csv(ROOT/'wide/cells.csv')
    data=raw[(raw.iso3!='PHL') & (raw.minimum_count>=50) & raw.gap.notna()].copy()
    data['extreme']=data.q5-data.q1
    data['name']=data.iso3.map(raw.groupby('iso3').country.last())
    table=data.pivot(index=['iso3','name','year'],columns='metric',values=['gap','extreme','bottom','top'])
    titles=['primary','secondary','higher']
    pairs=table['gap'][titles].dropna().reset_index()
    details=[]
    def add(label,iso,country,start,end,metrics=titles,measure='gap',threshold=0):
        x=table.loc[(iso,country,start),measure][metrics]
        y=table.loc[(iso,country,end),measure][metrics]
        if x.isna().any() or y.isna().any():return
        delta=(y-x).round(6).to_numpy()
        lowers=delta<0 if threshold==0 else delta<=-threshold
        code=''.join('N' if b else '=' if z==0 else 'W' if threshold==0 or z>=threshold else '.' for b,z in zip(lowers,delta))
        # A violation has a narrower gap at a higher stage but no qualifying narrowing below.
        violation=int(any(lowers[1:] & ~lowers[:-1]))
        details.append(dict(check=label,iso3=iso,country=country,start=start,end=end,
                       stages='|'.join(metrics),primary_change=delta[0],middle_change=delta[1],
                       higher_change=delta[2],directions=code,violation=violation))
    for (iso,country),g in pairs.groupby(['iso3','name']):
        years=sorted(g.year)
        if len(years)<2: continue
        lo,hi=years[0],years[-1]
        add('all_three',iso,country,lo,hi)
        add('outer_quintiles',iso,country,lo,hi,measure='extreme')
        add('at_least_five',iso,country,lo,hi,threshold=5)
        add('lower_secondary',iso,country,lo,hi,['primary','lower','higher'])
        add('four_years',iso,country,lo,hi,['primary','secondary','four'])
        add('current_attendance',iso,country,lo,hi,['primary','secondary','attendance'])
        add('latest_two',iso,country,years[-2],hi)
        for left,right in zip(years,years[1:]):add('successive',iso,country,left,right)
    d=pd.DataFrame(details)
    d.to_csv(ROOT/'nesting_by_country.csv',index=False,float_format='%.6f')
    rows=[]
    for check,q in d.groupby('check',sort=False):
        codes=q.directions.to_list()
        n=len(q)
        first,middle,last=(sum(code[j]=='N' for code in codes) for j in range(3))
        # These references condition on the three marginal counts. Shared survey
        # noise and real differences in historical development break exchangeability.
        random=np.nan
        if check=='all_three':
            assert n==q.iso3.nunique()
            random=comb(first,middle)/comb(n,middle)*comb(middle,last)/comb(n,last)
        counts=Counter(codes)
        rows.append(dict(check=check,countries=q.iso3.nunique(),windows=n,
                         primary_narrow=first,middle_narrow=middle,higher_narrow=last,
                         violations=q.violation.sum(),countries_with_violation=q[q.violation==1].iso3.nunique(),
                         perfect_nesting_if_exchangeable=random,
                         codes='|'.join(f'{k} {v}' for k,v in sorted(counts.items()))))
    pd.DataFrame(rows).to_csv(ROOT/'nesting_summary.csv',index=False,float_format='%.10f')
if __name__=='__main__':
    gap_intervals()
    order()
