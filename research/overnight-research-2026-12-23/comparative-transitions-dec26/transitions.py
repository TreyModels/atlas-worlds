"""Threshold brackets, with explicit treatment of missing and censored history."""
from pathlib import Path
import hashlib
import json
import numpy as np
import pandas as pd

OUT = Path(__file__).resolve().parent
LOCAL = Path.home() / 'overnight-research-local'
HIST = LOCAL / 'education-onset/history'
DATA = HIST / 'LeeLee_v1.dta'
ECON = LOCAL / 'historical/anchors/gdp-per-capita-maddison-project-database-2026-12-23.csv'


def milestone(series, threshold, gap):
    """First persistently high pair preceded by a low, on the observed series."""
    s = series.dropna().sort_index()
    if s.empty:
        return 'no_observations', None, None, None
    if s.iloc[0] >= threshold:
        return 'starts_above', None, int(s.index[0]), None
    years = s.index.to_list()
    for i in range(1,len(s)-1):
        a,b,c = years[i-1:i+2]
        if s.loc[a] < threshold <= min(s.loc[b],s.loc[c]):
            status = 'bounded' if max(b-a,c-b) <= gap else 'wide_gap'
            return status, int(a), int(b), int(c)
    if (s >= threshold).any():
        return 'unconfirmed_or_transient', None, None, None
    return 'below_in_record', None, None, None


def read_context(path):
    x = pd.read_csv(path, usecols=[1,2,3]).dropna()
    x.columns = ['code','year','value']
    return x.set_index(['code','year'],verify_integrity=True).value


def main():
    x = pd.read_stata(DATA,convert_categoricals=False)
    # Reuse the archived verified name-to-country mapping via its saved country ledger.
    mapping = pd.read_csv(HIST / 'episodes.csv')[['country','code']].drop_duplicates().set_index('country').code
    x['code'] = x.country.map(mapping)
    assert x.code.notna().all() and not x.duplicated(['code','sex','year']).any()
    inputs = {'fertility': HIST / 'fertility.csv','mortality': HIST / 'mortality.csv','gdp': ECON}
    ctx = {k:read_context(v) for k,v in inputs.items()}
    rows = []
    for (code,sex),g in x.groupby(['code','sex']):
        g = g.set_index('year').sort_index()
        for level, prior in [('pri', None),('sec','pri'),('ter','sec')]:
            for cut in (50,90):
                status,lo,hi,confirm = milestone(g[level],cut,5)
                row = dict(code=code, sex=sex, level=level, threshold=cut, status=status,
                           last_below=lo, first_above=hi, confirmed=confirm, n=g[level].count())
                if status=='bounded':
                    if prior:
                        row['previous_level_at_last_below'] = g.at[lo,prior]
                    for k,s in ctx.items():
                        for name,year in [('pre',lo-10),('base',lo),('high',hi),('post',hi+10)]:
                            row[k+'_'+name] = s.get((code,year),np.nan)
                rows.append(row)
    d = pd.DataFrame(rows)
    d.to_csv(OUT/'historical_country_transitions.csv',index=False)
    results=[]
    for (sex,level,cut),g in d.groupby(['sex','level','threshold']):
        h=g[g.status=='bounded']
        row=dict(sex=sex,level=level,threshold=cut,countries=len(g),bounded=len(h),
                 starts_above=(g.status=='starts_above').sum())
        pred=h.previous_level_at_last_below.dropna()
        row.update(previous_level_measured=len(pred),previous_level_median=pred.median(),
                   previous_level_below_90=(pred<90).sum(),previous_level_below_50=(pred<50).sum())
        for k in ctx:
            cols=[k+'_'+label for label in ['pre','base','high','post']]
            complete=h[cols].dropna()
            a,b,c,e=[complete[col] for col in cols]
            before,after=b-a,e-c
            if k=='gdp':
                before,after=100*(b/a-1),100*(e/c-1)
            if k=='mortality':
                before,after=100*(b/a-1),100*(e/c-1)
            row[k+'_n']=len(before)
            row[k+'_pre_median']=before.median()
            row[k+'_post_median']=after.median()
            row[k+'_paired_acceleration_median']=(after-before).median()
            row[k+'_pre_negative']=(before<0).sum()
        results.append(row)
    pd.DataFrame(results).to_csv(OUT/'historical_summary.csv',index=False)
    (OUT/'historical_hashes.json').write_text(json.dumps({p.name:hashlib.sha256(p.read_bytes()).hexdigest()
        for p in [DATA,HIST/'episodes.csv',*inputs.values()]},indent=2)+'\n')

if __name__=='__main__':
    main()
