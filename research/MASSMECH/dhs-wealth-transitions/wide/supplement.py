"""Recompute the separate WIDE/DHS descriptive comparison, using published cells only."""
from pathlib import Path
import hashlib, sys
import numpy as np
import pandas as pd
from scipy.stats import fisher_exact

OUT = Path(__file__).resolve().parent
EXPECTED = '0743ca6887a7f4e2e70cb199b4e389e170257817bdca6635cd71c099b6e61798'
CODES = {
    'primary': 'comp_prim_1524', 'secondary': 'comp_upsec_2029',
    'higher': 'comp_higher_2yrs_2529', 'lower': 'comp_lowsec_1524',
    'four': 'comp_higher_4yrs_2529', 'attendance': 'attend_higher_1822'}
MAIN = [('primary','secondary'), ('secondary','higher')]
LOCAL = ['PHL','KHM','IDN','VNM']
def save(frame, name):
    frame.to_csv(OUT / (name+'.csv'), index=False, float_format='%.8f')

def prepare(path):
    if hashlib.sha256(path.read_bytes()).hexdigest() != EXPECTED:
        raise ValueError("WIDE release differs from frozen April 2026 CSV")
    fields = ['iso_code','country','year','survey','wealth','category']
    d = pd.read_csv(path, encoding='latin1',low_memory=False,
        usecols=fields+[c+s for c in CODES.values() for s in ['_m','_no']])
    x = d[(d.survey=='DHS') & (d.category=='Wealth')].copy()
    # The source mixes Latin-1 and UTF-8 strings. Correct only the country label.
    x['country']=x.country.replace({"CÃ´te d'Ivoire":"Côte d'Ivoire"})
    assert not x.duplicated(['iso_code','year','wealth']).any()
    assert x.year.notna().all() and (x.year%1==0).all() and x.iso_code.notna().all()
    x['year'] = x.year.astype(int)
    x['q'] = x.wealth.str[-1].astype(int)
    assert set(x.q)=={1,2,3,4,5}
    rows = []
    for (iso, year),z in x.groupby(['iso_code','year']):
        assert z.country.nunique()==1
        v=z.set_index('q').reindex([1,2,4,5])
        for stage,c in CODES.items():
            m,n=v[c+'_m']*100,v[c+'_no']
            assert m.dropna().between(0,100).all()
            complete=m.notna().all() and n.notna().all()
            top,bottom=(m[5]+m[4])/2,(m[1]+m[2])/2
            rows.append(dict(survey='DHS',iso3=iso,country=z.country.iloc[0],age='mixed',
                year=year,metric=stage,top=top,bottom=bottom,gap=top-bottom,
                minimum_count=n.min() if complete else np.nan,
                n_rates=m.notna().sum(),n_bases=n.notna().sum(),
                **{'q'+str(i):m[i] for i in [1,2,4,5]}))
    frame=pd.DataFrame(rows).round(8)
    save(frame,'cells')
    return frame

def endpoints(frame, a, b, min_n=50, common=False):
    required = ['primary','secondary','higher'] if common else [a,b]
    rows=[]
    for iso,z in frame.groupby('iso3'):
        t=z[z.metric.isin(required)&(z.minimum_count>=min_n)&z.gap.notna()]
        ns=t.groupby('year').size()
        dates=ns[ns==len(required)].index
        e=dict(iso3=iso,country=z.country.iloc[-1],all_years=' '.join(map(str,sorted(z.year.unique()))),
               valid_years=' '.join(map(str,dates)),eligible_years=len(dates))
        if len(dates)<2:
            e.update(status='no eligible year' if dates.empty else 'one eligible year')
        else:
            e.update(status='origin' if iso=='PHL' else 'included',start=dates[0],end=dates[-1])
            for short,stage in [('x',a),('y',b)]:
                data=t[t.metric.eq(stage)].set_index('year')
                r=data.loc[dates[0]]
                s=data.loc[dates[-1]]
                for part in ['top','bottom','gap']:
                    e[short+'_'+part+'_start']=r[part]
                    e[short+'_'+part+'_end']=s[part]
                    e[short+'_'+part+'_change']=round(s[part]-r[part],6)
                e[short+'_q5q1_change']=round((s.q5-s.q1)-(r.q5-r.q1),6)
                assert abs(e[short+'_gap_change'] - (e[short+'_top_change']-e[short+'_bottom_change']))<2e-6
            e['both']=int(e['x_gap_change']<0 and e['y_gap_change']>0)
        rows.append(e)
    return pd.DataFrame(rows)

def describe(t, pair, check):
    z=t[t.status.eq('included')].copy()
    if check=='exclude_local': z=z[~z.iso3.isin(LOCAL)]
    if check=='decade': z=z[z.end-z.start>=10]
    if check=='interior':
        cols=['x_top_start','x_bottom_start','y_top_start','y_bottom_start']
        z=z[z[cols].ge(5).all(axis=1)&z[cols].le(95).all(axis=1)]
    field='_q5q1_change' if check=='extremes' else '_gap_change'
    x,y=z['x'+field],z['y'+field]
    nx,wy=(x<=-5,y>=5) if check=='five_points' else (x<0,y>0)
    A,B,C,D=map(int,[(nx&wy).sum(),(nx&~wy).sum(),(~nx&wy).sum(),(~nx&~wy).sum()])
    assert A+B+C+D==len(z)
    pct1=100*A/(A+B) if A+B else np.nan
    pct0=100*C/(C+D) if C+D else np.nan
    p=fisher_exact([[A,B],[C,D]],alternative='two-sided')[1] if check=='primary_analysis' else np.nan
    return dict(pair=pair,check=check,n=len(z),both=A,narrow_only=B,widen_only=C,neither=D,
                lower_ties=(x==0).sum(),upper_ties=(y==0).sum(),pct_if_narrow=pct1,pct_if_other=pct0,
                difference_pp=pct1-pct0,median_first_change=x.median(),median_next_change=y.median(),
                fisher_two_sided=p,holm_two=np.nan)

def run(path):
    frame=prepare(path)
    desc=[]; logs=[]
    for a,b in MAIN+[('primary','lower'),('secondary','four'),('secondary','attendance'),('lower','secondary')]:
        pair=a+'_'+b
        t=endpoints(frame,a,b)
        logs.append(t.assign(pair=pair,selection='n50'))
        if (a,b) in MAIN:
            for check in ['primary_analysis','extremes','five_points','interior','exclude_local','decade']:
                desc.append(describe(t,pair,check))
            for tag,min_n in [('n30',30),('n100',100),('common_three',50)]:
                alt=endpoints(frame,a,b,min_n,tag=='common_three')
                logs.append(alt.assign(pair=pair,selection=tag))
                desc.append(describe(alt,pair,tag))
        else:
            desc.append(describe(t,pair,'posthoc_lower_upper' if a=='lower' else 'alternate_measure'))
    result=pd.DataFrame(desc)
    tests=result['fisher_two_sided'].dropna().sort_values()
    assert len(tests)==2
    result.loc[tests.index,'holm_two'] = np.maximum.accumulate(np.minimum(1,tests.to_numpy()*[2,1]))
    save(result,'summary')
    save(pd.concat(logs,ignore_index=True),'endpoints')
    print(result[['pair','check','n','both','narrow_only','widen_only','neither','difference_pp','fisher_two_sided','holm_two']].round(3).to_string(index=False))

if __name__=='__main__':
    run(Path(sys.argv[1]))
