"""Re-fit the three manuscript designs with and without prior outcome growth on identical rows."""
import argparse
from pathlib import Path
import numpy as np
import pandas as pd
from textbook_audit import OUT, ROOT, STAGES, TAX, WAGE, estimate, extract, wdi


def supported(frame, prune_years=False):
    d = frame.dropna().copy()
    while True:
        n = len(d)
        d = d[d.groupby('code').code.transform('size') >= 2]
        if prune_years:
            d = d[d.groupby('year').code.transform('size') >= 2]
        if len(d) == n:
            return d


def compare(rows, key, d, controls, correlation=False, prune_years=False, outcome_start=None):
    d = supported(d[['code','year','x','y','prior',*controls]], prune_years)
    models = [('early_plus_growth',True,controls),('one_baseline',False,controls)]
    if outcome_start is not None:
        d['anchor_level']=d[outcome_start]+d.prior
        models.append(('anchor_only',False,['anchor_level' if k==outcome_start else k for k in controls]))
    for timing,use_prior,variables in models:
        fit = estimate(d, variables + (['prior'] if use_prior else []), correlation)
        row = dict(series=key, timing=timing, prior_growth=use_prior, first=d.year.min(), last=d.year.max(), **fit)
        for v in ['x','y']:
            row.update({v+'_mean':d[v].mean(),v+'_sd':d[v].std(),v+'_median':d[v].median()})
        rows.append(row)


def schools(rows):
    panel = pd.read_csv(ROOT/'cross-level-dec26/annual_panel.csv.gz').set_index(['code','year'])
    def at(name,k):
        v = panel[name].where(panel[name]>0)
        v.index = pd.MultiIndex.from_arrays([v.index.get_level_values(0),v.index.get_level_values(1)-k],names=panel.index.names)
        return 100*np.log(v)
    for name,a,b in [('primary_lower','primary_final','lower_roll'),('upper_tertiary','upper_roll','tertiary_roll'),('graduates_bachelors','admin_grad','admin_bach')]:
        d = pd.concat({v+str(i):at(col,k) for v,col in [('a',a),('b',b)] for i,k in enumerate([-3,0,3])},axis=1).dropna()
        d = d.assign(x=d.a1-d.a0,y=d.b2-d.b1,prior=d.b1-d.b0)
        controls=['a0','b0']
        if name=='primary_lower':
            for col in ['primary_age','lower_age']:
                d[col+'_pre']=at(col,0)-at(col,-3)
                d[col+'_post']=at(col,3)-at(col,0)
            extra=['primary_age_pre','primary_age_post','lower_age_pre','lower_age_post']
            d=d.dropna(subset=extra)
            compare(rows,'primary_lower_unadjusted',d.reset_index(),controls,outcome_start='b0')
            controls=controls+extra
        compare(rows,name,d.reset_index(),controls,outcome_start='b0')
        if name=='primary_lower':
            # Predates all growth: teachers per lower-secondary-age resident at t-3.
            d['staff']=((at('lower_staff',-3)-at('lower_age',-3))/100)/np.log(2)
            d=supported(d.reset_index())
            d['staff']=d.staff-d.staff.median()
            d['interaction']=d.x*d.staff
            f=d.rename(columns={'x':'intake','interaction':'x'})
            compare(rows,'intake_by_baseline_staff_doubling',f,controls+['intake','staff'])


def actors(rows):
    data=pd.read_csv(ROOT/'surplus-actors-dec26/modern_windows.csv.gz').query('h==5')
    for outcome,measure in [('hh_upper','prior_wage_gap_change'),('hh_tertiary','prior_wage_gap_change'),('upper_ger','firms_constraint'),('tertiary_ger','firms_constraint'),('tax_share','prior_spending_growth_all'),('log_tax_pc','prior_spending_growth_all')]:
        horizon=10 if measure=='prior_spending_growth_all' else 5
        d=data[data.outcome.eq(outcome)&data.measure.eq(measure)&data.future.eq(horizon)].rename(columns={'y_pre':'prior'})
        compare(rows,'actor_'+outcome,d,['baseline','income'],prune_years=True)


def economies(rows,raw,package):
    school=extract(raw/'comparative-transitions-dec26/sdg202611.zip','SDG_DATA_NATIONAL.csv',STAGES)
    g=pd.read_csv(next((raw/'historical/anchors').glob('gdp-per-capita-maddison*.csv'))).dropna(subset=['Code'])
    g=g.pivot(index='Code',columns='Year',values='GDP per capita')
    e=pd.read_csv(package/'09_relations/raw/eci_growth_proj_rankings.csv').query('in_rankings==True')
    for outcome,econ in {'GDP':np.log(g.where(g>0)),'ECI':e.pivot(index='country_iso3_code',columns='year',values='eci_sitc'),'tax':wdi(raw,TAX),'wage':wdi(raw,WAGE)}.items():
        for stage in STAGES:
            frames=[]
            for year in range(2000,2015):
                dates=[year-5,year,year+10]
                s=school[stage].reindex(columns=dates).set_axis(['s0','s1','s2'],axis=1)
                v=econ.reindex(columns=dates).set_axis(['e0','e1','e2'],axis=1)
                frames.append(s.join(v,how='inner').dropna().rename_axis('code').reset_index().assign(year=year))
            d=pd.concat(frames,ignore_index=True)
            for a,b in [('s','e'),('e','s')]:
                f=d.assign(x=d[a+'1']-d[a+'0'],y=d[b+'2']-d[b+'1'],prior=d[b+'1']-d[b+'0'])
                compare(rows,f'{outcome}_{stage}_{a}{b}',f,['s0','e0'],correlation=True,outcome_start=b+'0')


def main():
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument('--raw',type=Path,default=Path.home()/'overnight-research-local')
    ap.add_argument('--package',type=Path,default=Path.home()/'massification_package/massification-2026-11-20')
    args=ap.parse_args()
    rows=[]
    schools(rows)
    actors(rows)
    economies(rows,args.raw,args.package)
    results=pd.DataFrame(rows)
    original=results[results.prior_growth].set_index('series')
    assert np.isclose(original.loc['primary_lower','estimate'],0.3818492)
    ref=pd.read_csv(OUT/'textbook_macro_audit.csv').query('version=="reported"')
    names={'log_real_gdp_pc':'GDP','eci_sitc':'ECI',TAX:'tax',WAGE:'wage'}
    for r in ref.itertuples():
        row=original.loc[f'{names[r.outcome]}_{r.stage}_{r.direction.replace("_to_","")}']
        assert row.windows==r.windows and abs(row.estimate-r.estimate)<1e-6
    ref=pd.read_csv(ROOT/'surplus-actors-dec26/modern_estimates.csv').query('country_fe and phase=="all" and h==5')
    for r in ref.itertuples():
        if r.measure in ['firms_constraint','prior_wage_gap_change','prior_spending_growth_all'] and r.future==(10 if r.measure=='prior_spending_growth_all' else 5):
            key='actor_'+r.outcome
            if key in original.index and ((r.measure=='prior_wage_gap_change')==r.outcome.startswith('hh_')) and ((r.measure=='prior_spending_growth_all')==(r.outcome in ['tax_share','log_tax_pc'])):
                assert abs(original.loc[key,'estimate']-r.slope)<1e-5 and original.loc[key,'windows']==r.windows
    results.to_csv(OUT/'dynamics_results.csv',index=False,float_format='%.8g')
    m=results[results.series.str.endswith('_se')].copy()
    groups=[]
    for timing,d in m.groupby('timing'):
        d=d.sort_values('p_slope_zero').copy()
        d['holm_p']=np.minimum(1,np.maximum.accumulate(d.p_slope_zero.to_numpy()*np.arange(len(d),0,-1)))
        groups.append(d[['series','timing','prior_growth','p_slope_zero','holm_p']])
    pd.concat(groups).to_csv(OUT/'dynamics_family.csv',index=False,float_format='%.8g')


if __name__=='__main__':
    main()
