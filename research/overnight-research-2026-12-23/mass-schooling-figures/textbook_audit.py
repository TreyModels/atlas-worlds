"""Audit Figure 5, Table A3 and the Table 1 availability rule on the archived releases."""
from pathlib import Path
from zipfile import ZipFile
import argparse
import sys

import numpy as np
import pandas as pd
from scipy.stats import t

OUT = Path(__file__).resolve().parent
ROOT = OUT.parent
sys.path.insert(0, str(ROOT / 'global-goals-dec26'))
from analysis import extract

STAGES = ['CR.MOD.1', 'CR.MOD.2', 'CR.MOD.3', 'GER.5T8']
TAX = 'GC.TAX.TOTL.GD.ZS'
WAGE = 'SL.EMP.WORK.ZS'


def wdi(raw, name):
    with ZipFile(raw / 'global-goals-dec26' / (name + '.zip')) as z:
        path = next(p for p in z.namelist() if p.startswith('API_'))
        panel = pd.read_csv(z.open(path), skiprows=4).set_index('Country Code')
    return panel.filter(regex=r'^\d{4}$').rename(columns=int)


def estimate(frame, controls, correlation):
    # Remove both sets of fixed effects explicitly on the actual complete sample.
    d = frame.dropna().copy()
    d = d[d.groupby('code').code.transform('size') >= 2]
    flags = pd.get_dummies(d[['year','code']].astype(str), drop_first=True, dtype=float)
    z = np.column_stack([np.ones(len(d)), d[controls], flags])
    xy = d[['x','y']].to_numpy()
    b, _, rank, _ = np.linalg.lstsq(z, xy, rcond=None)
    x, y = (xy-z@b).T
    if correlation:
        x, y = x/np.linalg.norm(x), y/np.linalg.norm(y)
    beta = (x@y)/(x@x)
    g, n = d.code.nunique(), len(d)
    correction = np.sqrt(g/(g-1)*(n-1)/(n-rank-1))
    def cluster_se(scores):
        return correction*np.linalg.norm(pd.Series(scores).groupby(d.code.to_numpy()).sum())
    se = cluster_se(x*(y-beta*x)/(x@x))
    # Delta method for the correlation when both residual variances are estimated.
    se_r = cluster_se(x*y - beta*(x*x+y*y)/2) if correlation else se
    half = t.ppf(.975, g-1)*se
    half_r = t.ppf(.975, g-1)*se_r
    half90 = t.ppf(.95, g-1)*se_r
    return dict(systems=g, windows=n, estimate=beta, low=beta-half, high=beta+half,
                correlation_low=beta-half_r, correlation_high=beta+half_r,
                correlation_90_low=beta-half90, correlation_90_high=beta+half90,
                p_slope_zero=2*t.sf(abs(beta/se),g-1))


def regional_comparison(f, regions, controls, correlation):
    """Compare national and regional period effects on identical supported rows."""
    frame=f.dropna(subset=['x','y',*controls]).copy()
    frame['region']=frame.code.map(regions)
    frame=frame.dropna(subset=['region'])
    frame['period']=frame.region+' '+frame.year.astype(str)
    while True:
        n=len(frame)
        frame=frame[frame.groupby('code').code.transform('size')>=2]
        frame=frame[frame.groupby('period').code.transform('size')>=2]
        if len(frame)==n:
            break
    # Keep only fields entering the model so optional outcomes cannot affect support.
    f=frame[['x','y','year','code',*controls]]
    return {'common_year':estimate(f,controls,correlation),
            'region_year':estimate(f.assign(year=frame.period),controls,correlation)}


def area_map(raw):
    with ZipFile(raw/'comparative-transitions-dec26/sdg202611.zip') as z:
        m=pd.read_csv(z.open('SDG_REGION.csv'))
    names=['Central and Southern Asia','Eastern and South-Eastern Asia',
           'Northern Africa and Western Asia','Sub-Saharan Africa',
           'Europe and Northern America','Latin America and the Caribbean','Oceania']
    r=m[m.REGION_ID.isin(['SDG: '+name for name in names])].set_index('COUNTRY_ID').REGION_ID
    assert r.index.is_unique
    return r


def macro(raw, package):
    school = extract(raw/'comparative-transitions-dec26/sdg202611.zip', 'SDG_DATA_NATIONAL.csv', STAGES)
    gdp = pd.read_csv(next((raw/'historical/anchors').glob('gdp-per-capita-maddison*.csv'))).dropna(subset=['Code'])
    gdp = gdp.pivot(index='Code', columns='Year', values='GDP per capita')
    eci = pd.read_csv(package/'09_relations/raw/eci_growth_proj_rankings.csv').query('in_rankings==True')
    tax = wdi(raw,TAX)
    panels = {'log_real_gdp_pc':np.log(gdp.where(gdp>0)), 'eci_sitc':eci.pivot(index='country_iso3_code', columns='year',values='eci_sitc'),
              TAX:tax,WAGE:wdi(raw,WAGE)}
    rows=[]
    sensitivity=[]
    regions=area_map(raw)
    for key, reported in panels.items():
        for stage in STAGES:
            series=school[stage]
            versions={'reported':reported}
            if key==TAX:
                versions['screened']=reported.where(reported.ge(0)&reported.le(100))
            for version,values in versions.items():
                windows=[]
                for a in range(2000,2015):
                    yrs=[a-5,a,a+10]
                    s=series.reindex(columns=yrs).dropna(subset=yrs[:2]).set_axis(['s0','s1','s2'],axis=1)
                    e=values.reindex(columns=yrs).dropna().set_axis(['e0','e1','e2'],axis=1)
                    windows.append(s.join(e,how='inner').rename_axis('code').reset_index().assign(year=a))
                all_rows=pd.concat(windows,ignore_index=True)
                if key in ['log_real_gdp_pc','eci_sitc'] and stage=='CR.MOD.3':
                    f=all_rows.assign(x=all_rows.s1-all_rows.s0,y=all_rows.e2-all_rows.e1,pre=all_rows.e1-all_rows.e0)
                    cols=['x','y','s0','e0','pre','year','code']
                    comparisons={'allow_missing_future_schooling':estimate(f[cols],['s0','e0','pre'],True)}
                    comparisons.update(regional_comparison(f[f.s2.notna()],regions,['s0','e0','pre'],True))
                    sensitivity.extend(dict(outcome=key,specification=k,**v) for k,v in comparisons.items())
                d=all_rows.dropna()
                d=d[d.groupby('code').code.transform('size')>=2]
                bad=(~d[['e0','e1','e2']].apply(lambda v:v.between(0,100))).any(axis=1) if key==TAX else np.zeros(len(d),dtype=bool)
                for a,b in [('s','e'),('e','s')]:
                    f=d.assign(x=d[a+'1']-d[a+'0'], y=d[b+'2']-d[b+'1'], pre=d[b+'1']-d[b+'0'])
                    rows.append(dict(outcome=key,stage=stage,version=version,direction=a+'_to_'+b,
                                     flagged_windows=int(bad.sum()),flagged_systems=' '.join(sorted(d.loc[bad,'code'].unique())),
                                     **estimate(f,['s0','e0','pre'],True)))
    pd.DataFrame(sensitivity).to_csv(OUT/'textbook_macro_support.csv',index=False,float_format='%.7f')
    results=pd.DataFrame(rows)
    original=pd.read_csv(OUT/'economic_intervals.csv').query('period=="annual_origins_10y_followup"')
    replay=results.query('version=="reported"').merge(original,left_on=['outcome','stage','direction'],right_on=['economy','school','direction'],validate='one_to_one')
    assert len(replay)==32 and (replay.windows==replay.n).all()
    assert np.allclose(replay.estimate,replay.r,atol=5.1e-6) and np.allclose(replay.low_x,replay.low_y,atol=5.1e-6)
    # Conditional on the displayed school-first family, independent of earlier searches.
    families=[]
    for version in ['reported','screened']:
        f=results.query('direction=="s_to_e"').copy()
        f=f[(f.outcome!=TAX)|(f.version==version)].sort_values('p_slope_zero')
        assert len(f)==16
        f['holm_p']=np.minimum(1,np.maximum.accumulate(f.p_slope_zero.to_numpy()*np.arange(16,0,-1)))
        f['bh_q']=np.minimum(1,np.minimum.accumulate((f.p_slope_zero.to_numpy()*16/np.arange(1,17))[::-1])[::-1])
        f['family']=version
        families.append(f[['family','stage','outcome','p_slope_zero','holm_p','bh_q']])
    pd.concat(families).to_csv(OUT/'textbook_macro_family.csv',index=False,float_format='%.7f')
    results.to_csv(OUT/'textbook_macro_audit.csv',index=False,float_format='%.7f')


def progression():
    panel=pd.read_csv(ROOT/'cross-level-dec26/annual_panel.csv.gz').set_index(['code','year']).sort_index()
    def lagged(col,offset):
        s=100*np.log(panel[col].where(panel[col]>0))
        s.index=pd.MultiIndex.from_arrays([s.index.get_level_values('code'),s.index.get_level_values('year')-offset],names=s.index.names)
        return s
    def endpoints(x,y):
        return pd.concat({k+str(j):lagged(col,offset) for k,col in [('x',x),('y',y)]
                          for j,offset in enumerate([-3,0,3])},axis=1)
    def fit(d,adjust=False):
        f=d.assign(x=d.x1-d.x0,y=d.y2-d.y1,prev=d.y1-d.y0)
        c=['x0','y0','prev']+(['p_pre','p_post','q_pre','q_post'] if adjust else [])
        return estimate(f[['x','y']+c].reset_index(),c,False)
    prim=endpoints('primary_final','lower_roll')
    ages=endpoints('primary_age','lower_age')
    prim=prim.assign(p_pre=ages.x1-ages.x0,p_post=ages.x2-ages.x1,q_pre=ages.y1-ages.y0,q_post=ages.y2-ages.y1)
    upper=endpoints('upper_roll','tertiary_roll')
    matched=prim.dropna(subset=['x0','x1','x2','y0','y1','y2']).index.intersection(upper.dropna().index)
    rows=[]
    for name,d,adj in [('original',prim.dropna(),True),('allow_missing_future_intake',prim.drop(columns='x2'),True),
                       ('primary_on_shared_windows',prim.loc[matched],False),('tertiary_on_shared_windows',upper.loc[matched],False)]:
        r=fit(d,adj)
        rows.append(dict(specification=name,**{k:r[k] for k in ('systems','windows','estimate','low','high')},
                         **{'percent_'+k:100*(1.1**r[k]-1) for k in ('estimate','low','high')}))
    assert abs(rows[0]['percent_estimate']-3.70645)<.0001
    pd.DataFrame(rows).to_csv(OUT/'textbook_progression.csv',index=False,float_format='%.7f')


if __name__=='__main__':
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument('--raw',type=Path,default=Path.home()/'overnight-research-local')
    ap.add_argument('--package',type=Path,default=Path.home()/'massification_package/massification-2026-11-20')
    args=ap.parse_args()
    progression()
    macro(args.raw,args.package)
