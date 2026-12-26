"""Measure fertility timing, enrolment denominators and fiscal resources per eligible child."""
import argparse
import hashlib
import json
from pathlib import Path

import numpy as np
import pandas as pd

from scipy.stats import t

from textbook_audit import OUT, estimate, extract

STAGES = {
    'primary': ('CR.MOD.1', '20062', 'SAP.1', 15),
    'lower_secondary': ('CR.MOD.2', '20064', 'SAP.2', 18),
    'upper_secondary': ('CR.MOD.3', '20070', 'SAP.3', 21),
    'tertiary': ('GER.5T8', '25053', 'SAP.5T8', 20),
}


def save(table, name):
    table.to_csv(OUT / ('fertility_' + name + '.csv'), index=False, float_format='%.8g')


def mirror_series(path):
    frame = pd.DataFrame(json.loads(path.read_bytes()), columns=['code', 'year', 'value'])
    return frame.pivot(index='code', columns='year', values='value')


def timing(school, tfr, income, urban, region):
    results, windows = [], []
    for stage, (indicator, _, _, age) in STAGES.items():
        s = school[indicator]
        for clock in ['birth_years', 'recent']:
            periods = []
            for year in range(1995, 2020, 5):
                start = year-age if clock == 'birth_years' else year-5
                def col(panel, y):
                    return panel.reindex(index=region.index, columns=[y]).iloc[:, 0]
                frame = pd.DataFrame({
                    'x': col(tfr,start)-col(tfr,start+5), 'f0': col(tfr,start),
                    'y': col(s,year+5)-col(s,year), 's0': col(s,year),
                    'prior': col(s,year)-col(s,year-5),
                    'log_income': np.log(col(income,start)), 'urban': col(urban,start),
                    'region': region, 'year': year, 'fertility_start': start})
                periods.append(frame.rename_axis('code').reset_index())
            all_windows = pd.concat(periods, ignore_index=True)
            core = ['s0','f0','log_income','urban']
            for spec, controls, candidate in [
                ('levels', core, all_windows), ('levels_common',core,all_windows.dropna(subset=['prior'])),
                ('prior_trend',core+['prior'],all_windows),
                ('prior_regional_period',core+['prior'],all_windows.assign(
                    year=all_windows.region+' '+all_windows.year.astype(str)))]:
                d = candidate[['code','year','x','y',*controls]].dropna()
                if spec == 'prior_regional_period':
                    while len(d):
                        n = len(d)
                        d = d[d.groupby('code').code.transform('size').ge(2)]
                        d = d[d.groupby('year').code.transform('size').ge(2)]
                        if n == len(d):
                            break
                r = estimate(d, controls, False)
                corr = estimate(d, controls, True)['estimate']
                results.append(dict(stage=stage, clock=clock, spec=spec,
                                    partial_r2=corr**2, **{k:r[k] for k in [
                                        'estimate','low','high','p_slope_zero','systems','windows']}))
            windows.append(all_windows.dropna(subset=['x','y']).assign(stage=stage,clock=clock))
    result = pd.DataFrame(results)
    def holm(p):
        ordered = p.sort_values()
        return (ordered * np.arange(len(p),0,-1)).cummax().clip(upper=1).reindex(p.index)
    result['holm_four'] = result.groupby(['clock','spec']).p_slope_zero.transform(holm)
    save(result,'timing')
    save(pd.concat(windows),'windows')


def accounting(op, tfr, spending, region):
    pop = spending.population.unstack()
    records, fiscal = [], []
    for start, end in [(2000,2019),(2005,2015)]:
        def col(panel, y):
            return panel.reindex(index=region.index, columns=[y]).iloc[:,0]
        for stage, (_, roll, ages, _) in STAGES.items():
            base = pd.DataFrame({'region':region, 'n0':col(op[roll], start), 'n1':col(op[roll],end),
                                 'p0':col(op[ages],start),'p1':col(op[ages],end),
                                 'pop0':col(pop,start),'pop1':col(pop,end),
                                 'f0':col(tfr,start),'f1':col(tfr,end)}).dropna()
            base = base[(base[['n0','n1','p0','p1','pop0','pop1']]>0).all(axis=1)].copy()
            base['gain'] = 100*(base.n1/base.p1-base.n0/base.p0)
            for units in ['headcount','per_resident']:
                scale0, scale1 = (1,1) if units=='headcount' else (base.pop0,base.pop1)
                n0,n1,p0,p1 = base.n0/scale0,base.n1/scale1,base.p0/scale0,base.p1/scale1
                mix = 50*(n0+n1)*(1/p1-1/p0)
                provision = 50*(1/p0+1/p1)*(n1-n0)
                assert np.allclose(mix+provision,base.gain)
                records.append(base.assign(stage=stage,start=start,end=end,units=units,
                                           denominator=mix,numerator=provision).rename_axis('code').reset_index())
        for level,denom in [('primary',op['SAP.1']),('secondary',op['SAP.2']+op['SAP.3']),
                            ('tertiary',op['SAP.5T8'])]:
            cash = spending[level].unstack()
            f = pd.DataFrame({'region':region, 'budget0':col(cash,start),'budget1':col(cash,end),
                              'share0':col(denom,start)/col(pop,start),
                              'share1':col(denom,end)/col(pop,end)}).dropna()
            f = f[(f[['budget0','budget1','share0','share1']]>0).all(axis=1)].copy()
            f['per_resident'] = 100*np.log(f.budget1/f.budget0)
            f['age_mix'] = 100*np.log(f.share0/f.share1)
            f['per_eligible'] = 100*np.log((f.budget1/f.share1)/(f.budget0/f.share0))
            assert np.allclose(f.per_eligible,f.per_resident+f.age_mix)
            fiscal.append(f.assign(stage=level,start=start,end=end).rename_axis('code').reset_index())
    ledger = pd.concat(records)
    save(ledger,'enrolment_systems')
    steady = []
    for level,indicator in [('primary','299932'),('lower_secondary','999976'),('upper_secondary','999978')]:
        for (a,b),block in ledger.query('stage==@level and units=="headcount"').groupby(['start','end']):
            dur = op[indicator]
            stable = dur[a].eq(dur[b]) & dur[a].notna()
            g = block[block.code.isin(stable[stable].index)]
            steady.append(dict(stage=level,start=a,end=b,systems=len(g),gain=g.gain.mean(),
                               denominator=g.denominator.mean(),numerator=g.numerator.mean(),
                               falling_tfr=(g.f1<g.f0).sum(),
                               falling_tfr_growing_cohort=((g.f1<g.f0)&(g.p1>g.p0)).sum()))
    save(pd.DataFrame(steady),'stable_duration')
    rows = []
    for (stage,start,end,units), g in ledger.groupby(['stage','start','end','units']):
        for reg,q in [('All',g),*g.groupby('region')]:
            falling = q.f1 < q.f0
            rows.append(dict(stage=stage,start=start,end=end,units=units,region=reg,systems=len(q),
                             falling_tfr=falling.sum(),falling_tfr_growing_cohort=(falling & q.p1.gt(q.p0)).sum(),
                             mean_gain=q.gain.mean(), mean_denominator=q.denominator.mean(),
                             mean_numerator=q.numerator.mean(), median_denominator=q.denominator.median(),
                             smaller_absolute_cohort=q.p1.lt(q.p0).sum()))
    save(pd.DataFrame(rows),'enrolment_summary')
    fiscal = pd.concat(fiscal)
    save(fiscal,'budget_systems')
    group = fiscal.groupby(['stage','start','end'])
    save(group.agg(systems=('code','size'),per_resident=('per_resident','mean'),age_mix=('age_mix','mean'),
                   per_eligible=('per_eligible','mean'),median_age_mix=('age_mix','median')).reset_index(),'budget_summary')



def long_changes(school, tfr, income, urban, region):
    rows, inputs = [], []
    for stage,(indicator,_,_,age) in STAGES.items():
        s = school[indicator]
        # Two end dates in the same release move the approximate birth window back by age.
        a,b = 2000-age,2019-age
        frame = pd.concat(dict(y=s[2019]-s[2000],x=tfr[a]-tfr[b],s0=s[2000],
                               f0=tfr[a],income=np.log(income[a]),urban=urban[a],region=region),axis=1).dropna()
        inputs.append(frame.assign(prior=s[2000]-s[1995],stage=stage).rename_axis('code').reset_index())
        for spec in ['unadjusted','adjusted','prior_trend']:
            frame = frame.copy()
            if spec == 'prior_trend':
                frame['prior'] = s[2000]-s[1995]
                frame = frame.dropna()
            controls = np.ones((len(frame),1))
            if spec != 'unadjusted':
                controls = np.column_stack([controls,frame[['s0','f0','income','urban']],
                                            pd.get_dummies(frame.region,drop_first=True,dtype=float)])
            if spec == 'prior_trend':
                controls = np.column_stack([controls,frame.prior])
            xy = frame[['x','y']].to_numpy()
            x,y = (xy-controls@np.linalg.lstsq(controls,xy,rcond=None)[0]).T
            slope = (x@y)/(x@x)
            design = np.column_stack([controls,x])
            # HC3 downweights precision where a country has high leverage.
            hat = (design*np.linalg.pinv(design).T).sum(axis=1)
            valid = (1-hat)>1e-8
            se = np.linalg.norm(x[valid]*(y-slope*x)[valid]/(1-hat[valid]))/(x@x)
            half = t.ppf(.975,len(frame)-np.linalg.matrix_rank(design))*se
            rows.append(dict(stage=stage,spec=spec,systems=len(x),
                             estimate=slope,low=slope-half,high=slope+half,
                             partial_r2=np.corrcoef(x,y)[0,1]**2))
    save(pd.DataFrame(rows),'long_changes')
    save(pd.concat(inputs),'long_systems')


def household(raw, op, spending):
    geo = dict(pair.split(':') for pair in """AL:ALB AT:AUT BA:BIH BE:BEL BG:BGR CH:CHE CY:CYP CZ:CZE
    DE:DEU DK:DNK EE:EST EL:GRC ES:ESP FI:FIN FR:FRA HR:HRV HU:HUN IE:IRL IS:ISL IT:ITA LT:LTU
    LU:LUX LV:LVA ME:MNE MK:MKD MT:MLT NL:NLD NO:NOR PL:POL PT:PRT RO:ROU RS:SRB SE:SWE SI:SVN
    SK:SVK TR:TUR UK:GBR XK:XKX""".split())
    docs = json.loads((raw/'surplus-actors-dec26/eurostat.json').read_bytes())['series']['docs']
    records = []
    for doc in docs:
        dims = doc['dimensions']
        if dims['geo'] in geo:
            records.extend((geo[dims['geo']],int(year),dims['coicop'],pd.to_numeric(value,errors='coerce'))
                           for year,value in zip(doc['period'],doc['value']))
    hh = pd.DataFrame(records,columns=['code','year','purpose','value']).pivot(
        index=['code','year'],columns='purpose',values='value')
    rows = []
    for stage,key,denom in [('secondary','CP102',op['SAP.2']+op['SAP.3']),('tertiary','CP104',op['SAP.5T8'])]:
        per_resident = (hh[key]*1e6/spending.population).unstack()
        share = denom/spending.population.unstack()
        for a,b in [(2000,2019),(2005,2015)]:
            vals = pd.concat(dict(q0=per_resident[a],q1=per_resident[b],s0=share[a],s1=share[b]),axis=1).dropna()
            vals = vals[(vals>0).all(axis=1)]
            vals['per_resident'] = 100*np.log(vals.q1/vals.q0)
            vals['age_mix'] = 100*np.log(vals.s0/vals.s1)
            vals['per_eligible'] = 100*np.log((vals.q1/vals.s1)/(vals.q0/vals.s0))
            assert np.allclose(vals.per_eligible,vals.per_resident+vals.age_mix)
            rows.append(vals.assign(stage=stage,start=a,end=b).rename_axis('code').reset_index())
    all_rows = pd.concat(rows)
    save(all_rows,'household_systems')
    group = all_rows.groupby(['stage','start','end'])
    save(group.agg(systems=('code','size'),per_resident=('per_resident','mean'),age_mix=('age_mix','mean'),
                   per_eligible=('per_eligible','mean')).reset_index(),'household_summary')


if __name__ == '__main__':
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('--raw',type=Path,default=Path.home()/'overnight-research-local')
    p.add_argument('--mirror',type=Path,default=Path.home()/'atlas-work-2026-11-23/lead_verify/mirror/data/data')
    args = p.parse_args()
    sdg = args.raw/'comparative-transitions-dec26/sdg202611.zip'
    opri = args.raw/'astra-inputs/OPRI-202602.zip'
    spend = OUT.parent/'spending-growth-dec26/panel.csv.gz'
    inputs = [sdg,opri,spend,args.raw/'surplus-actors-dec26/eurostat.json'] + [
        args.mirror/file for file in ['fertility.json','urban.json','meta.json','gdppc_log.json']]
    (OUT/'fertility_inputs.json').write_text(json.dumps({f.name:hashlib.sha256(f.read_bytes()).hexdigest()
                                                         for f in inputs},indent=2)+'\n')
    school = extract(sdg,'SDG_DATA_NATIONAL.csv',[v[0] for v in STAGES.values()])
    op = extract(opri,'OPRI_DATA_NATIONAL.csv',[k for v in STAGES.values() for k in v[1:3]]
                 + ['299932','999976','999978'])
    region = pd.DataFrame(json.loads((args.mirror/'meta.json').read_bytes())).T.region.str.strip()
    region = region[region.ne('Aggregates')]
    tfr = mirror_series(args.mirror/'fertility.json')
    spend_panel = pd.read_csv(spend).set_index(['code','year'])
    # The packaged PPP series starts in 1990. Use the historical GDP snapshot for birth-period income.
    income_path = args.mirror/'gdppc_log.json'
    income,urban = mirror_series(income_path),mirror_series(args.mirror/'urban.json')
    timing(school,tfr,income,urban,region)
    long_changes(school,tfr,income,urban,region)
    household(args.raw,op,spend_panel)
    accounting(op,tfr,spend_panel,region)
