"""Sensitivity analyses requested in the two manuscript reviews. No new matching."""
from pathlib import Path
from zipfile import ZipFile
from importlib.util import spec_from_file_location, module_from_spec
import argparse

import numpy as np
import pandas as pd
from scipy.stats import t

OUT = Path(__file__).resolve().parent
ROOT = OUT.parent


def read_module(name, path):
    spec = spec_from_file_location(name, path)
    mod = module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def effect(d, controls, equal_weight=False, correlation=False):
    """Residualize with year and country indicators; CR1 interval by system."""
    flags = pd.get_dummies(d[['year','code']].astype(str),drop_first=True,dtype=float)
    z = np.column_stack([np.ones(len(d)),d[controls],flags])
    w = (1/d.groupby('code').code.transform('size')).to_numpy() if equal_weight else np.ones(len(d))
    z = z * np.sqrt(w)[:,None]
    xy = d[['x','y']].to_numpy()*np.sqrt(w)[:,None]
    b, _, rank, _ = np.linalg.lstsq(z,xy,rcond=None)
    x,y=(xy-z@b).T
    if correlation:
        x,y=x/np.linalg.norm(x),y/np.linalg.norm(y)
    slope=x@y/(x@x)
    scores=pd.Series(x*(y-slope*x)).groupby(d.code.to_numpy()).sum()
    n,g=len(d),d.code.nunique()
    half=t.ppf(.975,g-1)*np.linalg.norm(scores)/(x@x)*np.sqrt((g/(g-1))*((n-1)/(n-rank-1)))
    return dict(systems=g,windows=n,slope=slope,low=slope-half,high=slope+half)


def flow():
    cross=read_module('cross',ROOT/'cross-level-dec26/analyze.py')
    rows=[]
    for col in ['log_lower_roll','log_lower_staff']:
        # Exact endpoints and age controls shared by the paired specifications.
        p=cross.p
        frame=pd.DataFrame(index=p.index)
        for name,field in [('intake','log_primary_final'),('out',col),('pop1','primary_age'),('pop2','lower_age')]:
            s=p[field] if name in ['intake','out'] else 100*np.log(p[field].where(p[field]>0))
            for k,suffix in [(-3,'0'),(0,'1'),(3,'2')]:
                frame[name+suffix]=cross.at(s,k)
        d=frame.dropna().reset_index()
        d=d[d.groupby('code').code.transform('size').ge(2)].copy()
        for name in ['intake','out','pop1','pop2']:
            d[name+'_pre']=d[name+'1']-d[name+'0']
            d[name+'_post']=d[name+'2']-d[name+'1']
        d['x'],d['y']=d.intake_pre,d.out_post
        for adj in [False,True]:
            controls=['out_pre','intake0','out0']+(['pop1_pre','pop1_post','pop2_pre','pop2_post'] if adj else [])
            for eq in [False,True]:
                result=effect(d,controls,eq)
                rows.append(dict(outcome=col,ages_adjusted=adj,equal_system_weight=eq,**result,
                                 **{'pct_'+k:100*(1.1**result[k]-1) for k in ['slope','low','high']}))
    output=pd.DataFrame(rows)
    replay=output.query("outcome=='log_lower_roll' and ages_adjusted and not equal_system_weight").iloc[0]
    assert abs(replay.pct_slope-3.706449)<.0001
    output.to_csv(OUT/'flow_weights_staff.csv',index=False,float_format='%.6f')


def history():
    cells=pd.read_csv(ROOT/'global-history-dec26/historical_cells.csv').query('stage=="pri"')
    records=pd.read_csv(ROOT/'surplus-actors-dec26/state_crossings.csv').query('threshold==20 and policy=="funding"')
    rows=[]
    for r in records.itertuples():
        g=cells[cells.code.eq(r.code)].sort_values("year")
        entry=dict(country=r.country,code=r.code,funding=r.date,last_below=r.last_below,first_above=r.first_above)
        if pd.isna(r.last_below):
            if pd.isna(r.code):reason='no territorial join'
            elif pd.isna(r.date):reason='no dated funding'
            elif not g.empty and g.iloc[0].enrolment>=20:reason='already above at first observation'
            else:reason='no bounded sustained crossing'
            rows.append(dict(**entry,status=reason));continue
        hi,lo=int(r.first_above),int(r.last_below)
        z=g.set_index('year');names=z.loc[[lo,hi,hi+5],'source_token'].fillna('—').to_list()
        # Enclose this particular below-to-above transition in contiguous same-side
        # spells, using two named above-threshold observations for confirmation.
        lower=g[g.year.le(lo)].sort_values('year',ascending=False)
        lower=lower.loc[lower.enrolment.lt(20).cummin() & lower.named]
        upper=g[g.year.ge(hi)]
        upper=upper.loc[upper.enrolment.ge(20).cummin() & upper.named]
        a=lower.year.max()
        b=upper.year.min() if len(upper)>=2 else np.nan
        status='unbounded' if pd.isna(a) or pd.isna(b) else ('before' if r.date<=a else 'after' if r.date>b else 'inside')
        rows.append(dict(**entry,status=r.classification,confirmation=hi+5,sources=' / '.join(names),
                         named_left=a,named_right=b,named_order=status))
    pd.DataFrame(rows).to_csv(OUT/'funding_provenance.csv',index=False)
    cases=pd.read_csv(OUT/'threshold_cases.csv').query('cap==5')
    wide=cases.pivot(index=['level','case','year'],columns='comparison',values=['nearest','all_mean']).dropna()
    stats=[]
    for level,p in wide.groupby(level='level'):
        for col in wide.columns:
            stats.append(dict(level=level,method=col[0],geography=col[1],cases=len(p),median=p[col].median()))
    pd.DataFrame(stats).to_csv(OUT/'threshold_common_cases.csv',index=False,float_format='%.5f')


def fiscal():
    p=pd.read_csv(ROOT/'surplus-actors-dec26/modern_windows.csv.gz').query('measure=="prior_spending_growth_all" and h==5')
    rows=[]
    for outcome,q in p.groupby('outcome'):
        keys=q.groupby(['code','year']).future.nunique()
        keys=keys[keys==3].index
        for future,g in q.groupby('future'):
            frame=g.set_index(['code','year']).loc[keys].reset_index()
            while True:
                n=len(frame)
                for group in ['code','year']:
                    frame=frame[frame.groupby(group).x.transform('size')>=2]
                if len(frame)==n:break
            rows.append(dict(outcome=outcome,future=future,**effect(frame,['baseline','y_pre','income'])))
    pd.DataFrame(rows).to_csv(OUT/'fiscal_common_windows.csv',index=False,float_format='%.7f')


def economies(raw,package):
    read=read_module('goal_inputs',ROOT/'global-goals-dec26/analysis.py')
    zpath=raw/'comparative-transitions-dec26/sdg202611.zip'
    school=read.extract(zpath,'SDG_DATA_NATIONAL.csv',['CR.MOD.3'])['CR.MOD.3']
    with ZipFile(zpath) as z:
        countries=pd.read_csv(z.open('SDG_REGION.csv'))
    areas=['Central and Southern Asia','Eastern and South-Eastern Asia','Northern Africa and Western Asia','Sub-Saharan Africa','Europe and Northern America','Latin America and the Caribbean','Oceania']
    members={area:set(countries.loc[countries.REGION_ID.eq('SDG: '+area),'COUNTRY_ID']) for area in areas}
    gdp=pd.read_csv(next((raw/'historical/anchors').glob('gdp-per-capita-maddison*.csv'))).dropna(subset=['Code'])
    gdp=gdp.pivot(index='Code',columns='Year',values='GDP per capita')
    eci=pd.read_csv(package/'09_relations/raw/eci_growth_proj_rankings.csv').query('in_rankings==True')
    outcomes={'log_real_gdp_pc':np.log(gdp.where(gdp>0)), 'eci_sitc':eci.pivot(index='country_iso3_code',columns='year',values='eci_sitc')}
    rows=[]
    for name,values in outcomes.items():
        frames=[]
        for a in range(2000,2015):
            years=[a-5,a,a+10]
            s=school.reindex(columns=years).dropna();e=values.reindex(columns=years).dropna()
            s.columns=['s0','s1','s2'];e.columns=['e0','e1','e2']
            frames.append(s.join(e,how='inner').rename_axis('code').reset_index().assign(year=a))
        d=pd.concat(frames)
        d['x'],d['y'],d['ypre']=d.s1-d.s0,d.e2-d.e1,d.e1-d.e0
        for exc,exclude in {'None':set(),**members}.items():
            sub=d[~d.code.isin(exclude)]
            sub=sub[sub.groupby('code').code.transform('size').ge(2)]
            rows.append(dict(outcome=name,omitted=exc,**effect(sub,['ypre','s0','e0'],correlation=True)))
    df=pd.DataFrame(rows)
    original=pd.read_csv(OUT/'economic_intervals.csv').query("school=='CR.MOD.3' and direction=='s_to_e' and period=='annual_origins_10y_followup'").set_index('economy')
    for r in df.query("omitted=='None'").itertuples():
        ref=original.loc[r.outcome]
        assert r.windows==ref.n and abs(r.slope-ref.r)<1e-5 and abs(r.low-ref.low)<1e-5
    df.to_csv(OUT/'economic_region_omissions.csv',index=False,float_format='%.6f')


if __name__=='__main__':
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument('--raw',type=Path,default=Path.home()/'overnight-research-local')
    ap.add_argument('--package',type=Path,default=Path.home()/'massification_package/massification-2026-11-20')
    args=ap.parse_args()
    history()
    flow()
    fiscal()
    economies(args.raw,args.package)
