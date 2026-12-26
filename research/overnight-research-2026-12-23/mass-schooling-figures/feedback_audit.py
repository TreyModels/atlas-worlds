"""Audit the sign count, stage contrasts and survey-source comparisons on shared observations."""
import argparse
import hashlib
from pathlib import Path

import numpy as np
import pandas as pd
from scipy.stats import hypergeom, t
from feedback import OUT, fit, extract


def independent_overlap(n, a, b, c):
    # Two draws without replacement, independent conditional on the three fixed margins.
    k = np.arange(n+1)
    ab = hypergeom.pmf(k,n,a,b)
    probs = np.zeros(n+1)
    for j in np.flatnonzero(ab>0):
        probs += ab[j]*hypergeom.pmf(k,n,int(j),c)
    return probs


def sign_count(pairs):
    rows = []
    for method,measure in [('global_long','post'),('survey_long','reported'),('survey_observed','reported')]:
        d = pairs.query('method==@method and measure==@measure').dropna(
            subset=['primary','lower','fewer','base_income','primary0','lower0','f0'])
        signs = d[['primary','fewer','lower']].gt(0)
        observed = int(signs.all(axis=1).sum())
        for stratified in [False, True]:
            groups = signs.groupby(d.region) if stratified else [('all',signs)]
            dist = np.array([1.])
            for _,group in groups:
                dist = np.convolve(dist,independent_overlap(len(group),*group.sum()))
            assert abs(dist.sum()-1)<1e-9
            interval = np.searchsorted(dist.cumsum(),[.025,.975])
            rows.append(dict(method=method,within_region=stratified,systems=len(d),observed=observed,
                             primary_rise=signs.primary.sum(),fertility_fall=signs.fewer.sum(),
                             lower_rise=signs.lower.sum(),expected=dist@np.arange(len(dist)),
                             lo95=interval[0],hi95=interval[1],right_tail=dist[observed:].sum()))
    return pd.DataFrame(rows)


def slope_influence(d, x, y, controls):
    region = pd.get_dummies(d.region,drop_first=True,dtype=float)
    z = np.column_stack([np.ones(len(d)),d[controls],region])
    xy = d[[x,y]].to_numpy()
    u,v = (xy-z@np.linalg.lstsq(z,xy,rcond=None)[0]).T
    beta = u@v/(u@u)
    design = np.column_stack([z,u])
    lever = (design*np.linalg.pinv(design).T).sum(axis=1)
    # In a singleton region the observation is absorbed by its indicator.
    valid = 1-lever>1.e-8
    assert np.all(abs(u[~valid])<1e-7)
    influence = np.zeros(len(d))
    influence[valid] = u[valid]*(v[valid]-beta*u[valid])/((1-lever[valid])*(u@u))
    return beta,influence,len(d)-np.linalg.matrix_rank(design)


def paired_contrasts(pairs):
    rows = []
    for method,measure in [('global_long','post'),('survey_long','reported')]:
        d = pairs.query('method==@method and measure==@measure').dropna(
            subset=['primary','secondary','lower','upper','base_income','primary0','secondary0','lower0','upper0','f0']).copy()
        ctl = ['base_income','f0']+(['year','span'] if method=='survey_long' else [])
        slopes = {}
        for stage in ['primary','secondary']:
            d['x'] = d[stage]/10
            slopes[stage] = slope_influence(d,'x','fewer',ctl+[stage+'0'])
        d['x'] = d.primary/10
        for outcome in ['lower','upper']:
            slopes[outcome] = slope_influence(d,'fewer',outcome,ctl+['primary0',outcome+'0','x'])
        for a,b in [('primary','secondary'),('lower','upper')]:
            beta = slopes[a][0]-slopes[b][0]
            se = np.linalg.norm(slopes[a][1]-slopes[b][1])
            df = min(slopes[a][2],slopes[b][2])
            half = t.ppf(.975,df)*se
            rows.append(dict(method=method,contrast=a+'_minus_'+b,systems=len(d),estimate=beta,
                             first=slopes[a][0],second=slopes[b][0],low=beta-half,high=beta+half,
                             two_sided_p=2*t.sf(abs(beta/se),df)))
    return pd.DataFrame(rows)


def survey_sources(pairs):
    obs = pairs.query('method=="survey_observed" and measure=="reported"').copy()
    modelled = pd.read_csv(OUT/'feedback_survey.csv').set_index(['code','year'])
    for name,g in [('published_survey',obs.copy()),('modelled_at_same_waves',obs.copy())]:
        if name=='modelled_at_same_waves':
            # At lower secondary both designs index the survey year itself.
            def at(year):
                ix = pd.MultiIndex.from_arrays([g.code,year])
                return modelled.lower.reindex(ix).to_numpy()
            g['lower0'] = at(g.year)
            g['lower'] = at(g.end)-g.lower0
        common = modelled.lower.reindex(pd.MultiIndex.from_arrays([g.code,g.year])).notna().to_numpy()
        common = common & modelled.lower.reindex(pd.MultiIndex.from_arrays([g.code,g.end])).notna().to_numpy()
        yield from [dict(r,source=name) for r in fit(g.loc[common],'survey_observed','reported','base','primary','lower')]


def earlier_schooling(pairs, raw):
    # All comparison schooling outcomes at the earlier endpoints predate any births in the WPP 25–39 window.
    path = raw/'comparative-transitions-dec26/BL2013_MF_v2.2.csv'
    school = pd.read_csv(path).query('agefrom==20 and ageto==24').copy()
    school.loc[school.country.eq('Republic of Moldova'),'WBcode'] = 'MDA'
    school.loc[school.country.eq('Serbia'),'WBcode'] = 'SRB'
    school['attain'] = (school.lsc+school.lh).where((school.lsc+school.lh).between(0,100.015)).clip(upper=100)
    s = school.pivot(index='WBcode',columns='year',values='attain')
    d = pairs.query('method=="global_long" and measure=="post"').set_index('code').copy()
    for date in [1950,1970,1990,2010]:
        d['attain'+str(date)] = s[date]
    d = d.dropna(subset=['upper','upper0','fewer','primary','primary0','base_income','f0',
                         'attain1950','attain1970','attain1990','attain2010'])
    d['x'] = d.primary/10
    rows = []
    for name,a,b in [('earlier_attainment',1950,1970),('later_attainment',1990,2010),
                     ('later_UIS_upper',1996,2016)]:
        if name=='later_UIS_upper':
            d['y0'],d['y'] = d.upper0,d.upper
        else:
            d['y0'] = d['attain'+str(a)]
            d['y'] = d['attain'+str(b)]-d.y0
        for spec,controls in [('region_only',[]),('published_second_leg',['x','primary0','base_income','f0','y0'])]:
            beta,infl,df = slope_influence(d,'fewer','y',controls)
            half = t.ppf(.975,df)*np.linalg.norm(infl)
            rows.append(dict(outcome=name,first=a,last=b,spec=spec,systems=len(d),estimate=beta,
                             low=beta-half,high=beta+half,extra_input_sha256=hashlib.sha256(path.read_bytes()).hexdigest()))
    return pd.DataFrame(rows)


def female_endpoints(pairs,raw):
    stages = [('primary','primary',15,'CR.MOD.1.F'),('primary','lower_secondary',18,'CR.MOD.2.F'),
              ('secondary','upper_secondary',21,'CR.MOD.3.F')]
    data = extract(raw/'comparative-transitions-dec26/sdg202611.zip','SDG_DATA_NATIONAL.csv',[v[3] for v in stages])
    frame = pairs.query('method=="global_long" and measure=="post"').set_index('code')
    rows = []
    for stage,endpoint,age,indicator in stages:
        d = frame.copy()
        panel = data[indicator]
        d['girls0'] = panel[1975+age]
        d['girls'] = panel[1995+age]-d.girls0
        estimates = fit(d.reset_index(),'global_long','post','base',stage,'girls')
        rows.extend(dict(row,outcome=endpoint) for row in estimates)
    results = pd.DataFrame(rows)
    p = results.groupby('outcome').p_both_positive.first().sort_values()
    results['holm_three'] = results.outcome.map((p*np.arange(len(p),0,-1)).cummax().clip(upper=1))
    return results


def family():
    e = pd.read_csv(OUT/'feedback_estimates.csv')
    baseline = e.query('variant=="base" and leg=="school_to_fewer"').sort_values('p_both_positive').copy()
    assert len(baseline)==32
    baseline['holm_32_baseline'] = (baseline.p_both_positive*np.arange(32,0,-1)).cummax().clip(upper=1)
    return baseline[['method','fertility','stage','outcome','p_both_positive','holm_both','holm_32_baseline']]


if __name__=='__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--raw',type=Path,default=Path.home()/'overnight-research-local')
    raw = parser.parse_args().raw
    pairs = pd.read_csv(OUT/'feedback_pairs.csv')
    for name,results in [('signs',sign_count(pairs)),('contrasts',paired_contrasts(pairs)),
                         ('sources',pd.DataFrame(survey_sources(pairs))),('multiplicity',family()),
                         ('timing',earlier_schooling(pairs,raw)),('girls',female_endpoints(pairs,raw))]:
        results.to_csv(OUT/f'feedback_audit_{name}.csv',index=False,float_format='%.8g')
