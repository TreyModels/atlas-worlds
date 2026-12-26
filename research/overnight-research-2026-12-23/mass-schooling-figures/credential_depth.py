"""Test whether cross-level schooling progression varies with existing job formality."""
import argparse
import json
from pathlib import Path

import numpy as np
import pandas as pd

OUT = Path(__file__).resolve().parent


def build(raw, mirror):
    from textbook_audit import extract
    keys = ['CR.MOD.2','CR.MOD.3','GER.5T8']
    school = extract(raw/'comparative-transitions-dec26/sdg202611.zip','SDG_DATA_NATIONAL.csv',keys)
    surveys = pd.read_csv(raw/'global-goals-dec26/informal.csv.gz')
    surveys = surveys[surveys.sex.eq('SEX_T') & surveys.source.str.startswith(('BA:', 'BB:'))
                      & surveys.obs_status.isna() & surveys.obs_value.between(0,100)
                      & surveys.classif1.eq('ECO_SECTOR_TOTAL')]
    form = surveys.sort_values('source').drop_duplicates(['ref_area','time']).set_index(['time','ref_area'])
    meta = json.loads((mirror/'meta.json').read_text())
    income = pd.DataFrame(json.loads((mirror/'gdppc_log.json').read_text()),columns=['code','year','value'])
    income = income.pivot(index='code',columns='year',values='value')
    frames = []
    for span in (3,5):
        for year in sorted(set(form.index.get_level_values(0))):
            if year + 2*span > 2024 or year not in income: continue
            survey = form.loc[year]
            for low, high in zip(keys, keys[1:]):
                dates = [year,year+span,year+2*span]
                lower, upper = school[low], school[high]
                if not set(dates).issubset(upper.columns) or not set(dates[:2]).issubset(lower.columns): continue
                d = survey[['source']].assign(formal=100-survey.obs_value)
                d['log_income'] = np.log(income[year].where(income[year]>0))
                d['region'] = [meta.get(code,{}).get('region','').strip() for code in d.index]
                d['lower0'], d['lower1'] = lower[year], lower[year+span]
                d['upper0'], d['upper1'], d['upper2'] = (upper[z] for z in dates)
                d = d[d.region.ne('') & d.region.ne('Aggregates')].dropna()
                frames.append(d.rename_axis('code').reset_index().assign(year=year,span=span,lower=low,upper=high))
    pd.concat(frames).to_csv(OUT/'credential_depth_windows.csv',index=False,float_format='%.12g')


def analyze():
    from textbook_audit import estimate
    data = pd.read_csv(OUT/'credential_depth_windows.csv')
    results = []
    for (span,stage),group in data.groupby(['span','upper']):
        d = group[group.groupby('code').code.transform('size')>=2].copy()
        d['gain'] = (d.lower1-d.lower0)/10
        d['formal10'] = (d.formal-50)/10
        d['x'] = d.formal10*d.gain
        d['y'] = d.upper2-d.upper1
        d['prior'] = d.upper1-d.upper0
        d['gain_by_lower'] = d.gain*(d.lower0-d.lower0.mean())/10
        d['gain_by_upper'] = d.gain*(d.upper0-d.upper0.mean())/10
        base = ['gain','formal10','lower0','upper0','log_income']
        settings = {'early':base,'prior_progress':base+['prior'],
                    'prior_and_stage_levels':base+['prior','gain_by_lower','gain_by_upper']}
        for spec,controls in settings.items():
            fit = estimate(d[['code','year','x','y',*controls]],controls,False)
            results.append(dict(span=span,upper=stage,spec=spec,**{k:fit[k] for k in ['systems','windows','estimate','low','high','p_slope_zero']}))
    pd.DataFrame(results).to_csv(OUT/'credential_depth_results.csv',index=False,float_format='%.10g')


if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--raw',type=Path,default=Path.home()/'overnight-research-local')
    p.add_argument('--mirror',type=Path,default=Path.home()/'atlas-work-2026-11-23/lead_verify/mirror/data/data')
    p.add_argument('--from-archive',action='store_true')
    args=p.parse_args()
    if not args.from_archive: build(args.raw,args.mirror)
    analyze()
