"""Upper-secondary expansion in the fixed set of 29 systems. Run with --build to refresh inputs."""
import argparse
from pathlib import Path
import sys
import numpy as np
import pandas as pd

OUT = Path(__file__).resolve().parent
PARENT = OUT.parent
sys.path.insert(0, str(PARENT))

def save(df, name):
    df.to_csv(OUT/name, index=False, float_format='%.12g')

def build(opri):
    from textbook_audit import extract
    cohort = pd.read_csv(PARENT/'youth_count_changes.csv').query("level=='upper' and age_change<=0").set_index('code')
    assert len(cohort) == 29 and cohort.pupil_change.gt(0).sum() == 18
    idx = ['code','year']
    data = pd.read_csv(PARENT/'youth_panel.csv.gz').query('code in @cohort.index').set_index(idx)
    panel = data.query("level=='upper'")[['roll','public','staff','age','duration','completion','outside_rate','region']].copy()
    panel = panel.rename(columns={'staff':'teachers','duration':'upper_years','completion':'upper_completion'})
    for stage in ['primary','lower']:
        s = data.query('level==@stage')
        panel[stage+'_rate'] = s.completion
        panel[stage+'_years'] = s.duration
        panel[stage+'_roll'] = s['roll']
    panel['expanded'] = panel.index.get_level_values('code').map(cohort.pupil_change.gt(0))
    series = pd.read_csv(PARENT.parent/'cross-level-dec26/annual_panel.csv.gz').set_index(idx)
    panel['primary_grade_age'] = series.primary_age
    panel['primary_last_intake'] = series.primary_final
    sector = pd.read_csv(PARENT/'sector_panel.csv.gz').query("level=='upper'").set_index(idx)
    panel['public_teachers'] = sector.teachers
    keys = ['X.PPPCONST.3.FSGOV','XSPENDP.3.FDPUB.FNCAP']
    raw = extract(opri,'OPRI_DATA_NATIONAL.csv',keys)
    for key,name in zip(keys,['gov_spend','capital_share']):
        panel[name] = raw[key].stack().rename_axis(idx)
    panel = panel.reset_index().query('1980<=year<=2023').sort_values(idx)
    save(panel,'annual.csv')

def series_for_cohorts(g, shift=4):
    """Sum estimated primary completers over the cohorts due to occupy the upper grades."""
    def get(col, years):
        return g[col].reindex(years).to_numpy(dtype=float)
    rows = []
    for y in range(2000,2020):
        u,l = g.loc[y,['upper_years','lower_years']]
        row = {'year':y}
        if pd.notna(u) and pd.notna(l) and int(u)==u and int(l)==l and min(u,l)>0:
            lower_end = y-1-np.arange(int(u))
            pri_end = lower_end-int(l)
            population = get('primary_grade_age',pri_end)
            primary = get('primary_rate',pri_end+shift)/100
            lower = get('lower_rate',lower_end+shift)/100
            row['primary_pool_resident'] = g.at[y,'age'] * primary.mean()
            row.update(base_cohorts=population.sum(),primary_pool=(population*primary).sum(),
                       lower_pool=(population*lower).sum(),
                       intake_pool=get('primary_last_intake',pri_end).sum())
        rows.append(row)
    return pd.DataFrame(rows).set_index('year')

def crossing(series, threshold):
    """Earliest possible and earliest observed two-year run above a fixed baseline."""
    s = series.reindex(range(2000,2020))
    if not (s.iloc[0]>0):
        return (np.nan,np.nan,'no baseline')
    good = s >= s.iloc[0]*(1+threshold)
    def first(v):
        pairs = v & v.shift(-1,fill_value=False)
        return pairs[pairs].index.min() if pairs.any() else np.nan
    a,b = first(good|s.isna()),first(good)
    return a,b,'observed' if pd.notna(b) else ('missing years' if pd.notna(a) else 'no crossing')

def order(a,b):
    if 'no baseline' in (a[2],b[2]): return 'missing baseline'
    if any(pd.isna(x[1]) for x in (a,b)):
        if any(x[2]=='missing years' for x in (a,b)): return 'unresolved missing years'
        return 'one or both never reached threshold'
    if a[1]<b[0]: return 'driver first'
    if b[1]<a[0]: return 'pupils first'
    if a[0]==a[1]==b[0]==b[1]: return 'same year'
    return 'unresolved missing years'

def analyze():
    panel = pd.read_csv(OUT/'annual.csv').set_index('year')
    decomposition, ledger, dates, windows = [],[],[],[]
    drivers = ['primary_finishers','primary_last_intake','primary_pool','intake_pool','lower_roll','teachers','public_teachers','public','gov_spend']
    for code,g in panel.groupby('code'):
        expanded=bool(g.expanded.iloc[0])
        g=g.sort_index()
        for shift in [3,4,5]:
            p=series_for_cohorts(g,shift).reindex(columns=['primary_pool_resident','base_cohorts','primary_pool','lower_pool','intake_pool'])
            j=g.join(p)
            # Modelled graduation at the expected primary date; this is retrospective.
            j['primary_finishers']=j.primary_grade_age*j.primary_rate.shift(-shift)/100
            j['private']=j['roll']-j.public
            diff={}
            for k in ['roll','age','public','teachers','public_teachers','gov_spend','capital_share','upper_completion',
                      'outside_rate','private','primary_finishers','primary_last_intake','lower_roll','primary_rate','lower_rate',*p.columns]:
                a,b=j.loc[[2000,2019],k]
                diff[k+'_change']=b-a
                if a>0 and b>0: diff[k+'_loggrowth']=100*np.log(b/a)
            def growth(k):return diff.get(k+'_loggrowth',np.nan)
            # Identity: U = P * (L/P) * (U/L), with P,L aggregate estimates for aligned cohorts.
            decomposition.append(dict(code=code,region=g.region.iloc[0],expanded=expanded,age_shift=shift,**diff,
                beyond_primary=growth('roll')-growth('primary_pool'),
                lower_per_primary=growth('lower_pool')-growth('primary_pool'),
                upper_per_lower=growth('roll')-growth('lower_pool'),
                primary_rate_component=growth('primary_pool')-growth('base_cohorts')))
            if shift!=4: continue
            ledger.append(j.loc[2000:2019].reset_index())
            for threshold in [.05,.10,.15]:
                outcome=crossing(j['roll'],threshold)
                for k in drivers:
                    a=crossing(j[k],threshold)
                    dates.append(dict(code=code,expanded=expanded,threshold=threshold,driver=k,
                        driver_possible=a[0],driver_observed=a[1],driver_status=a[2],
                        pupils_possible=outcome[0],pupils_observed=outcome[1],pupils_status=outcome[2],
                        order=order(a,outcome)))
            # No shared observations in the predictor/response windows. Keep both directions on identical rows.
            for t in range(2003,2016):
                for k in ['primary_finishers','primary_last_intake','lower_roll','teachers','public_teachers','gov_spend','public']:
                    a=j.loc[[t-3,t,t+1,t+4],[k,'roll','age']]
                    if a.isna().any().any() or a.le(0).any().any(): continue
                    v=np.log(a.to_numpy(dtype=float))
                    prev=100*(v[1]-v[0]);later=100*(v[3]-v[2])
                    windows.append(dict(code=code,year=t,expanded=expanded,driver=k,early=prev[0],later=later[0],
                         early_pupils=prev[1],later_pupils=later[1],age_gain=prev[2]))
    save(pd.DataFrame(decomposition),'country_changes.csv')
    save(pd.concat(ledger),'aligned.csv')
    save(pd.DataFrame(dates),'timing.csv')
    save(pd.DataFrame(windows),'windows.csv')

if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--build',type=Path,metavar='OPRI_ZIP')
    args=p.parse_args()
    if args.build: build(args.build)
    analyze()
