"""Compare subsequent girls' completion among countries with similar primary gains."""
import argparse
import json
from pathlib import Path

import numpy as np
import pandas as pd
from scipy.optimize import Bounds, LinearConstraint, milp
from scipy.sparse import csc_matrix

OUT = Path(__file__).resolve().parent
STAGES = dict(primary='CR.MOD.1.F', lower='CR.MOD.2.F', upper='CR.MOD.3.F')
MATCH = dict(primary_gain=3, primary0=20, lower0=20, upper0=20, jobs0=20, log_income=1)


def build_inputs(raw, mirror):
    from textbook_audit import WAGE, wdi, extract

    sdg = extract(raw/'comparative-transitions-dec26/sdg202611.zip', 'SDG_DATA_NATIONAL.csv', list(STAGES.values()))
    teachers = extract(raw/'astra-inputs/OPRI-202602.zip', 'OPRI_DATA_NATIONAL.csv', ['20182'])['20182']
    wage = wdi(raw, WAGE)
    meta = json.loads((mirror/'meta.json').read_text())
    regions = pd.Series({k:v['region'].strip() for k,v in meta.items() if v['region'].strip() != 'Aggregates'})
    income = pd.DataFrame(json.loads((mirror/'gdppc_log.json').read_text()), columns=['code','year','value'])
    income = income.pivot(index='code', columns='year', values='value')
    informal = pd.read_csv(raw/'global-goals-dec26/informal.csv.gz')
    informal = informal[informal.classif1.eq('ECO_SECTOR_TOTAL') & informal.obs_status.isna() &
                        informal.source.str.startswith(('BA:', 'BB:')) & informal.obs_value.between(0,100)].copy()
    informal['share'] = 100 - informal.obs_value
    frames = []
    for y in (2005, 2009):
        base = pd.DataFrame({'region':regions, 'log_income':np.log(income[y].where(income[y]>0))}).dropna(subset=['region'])
        for stage, indicator in STAGES.items():
            for j in range(3):
                base[stage+str(j)] = sdg[indicator][y+5*j]
        base['primary_gain'] = base.primary1-base.primary0
        for j in (1, 2):
            base['staff'+str(j)] = teachers[y+5*j].where(teachers[y+5*j]>0)
        for name, sex in [('formal','SEX_T'), ('women_formal','SEX_F'), ('wage','all')]:
            if name == 'wage':
                jobs = wage[[y,y+5]].set_axis(['jobs0','jobs1'], axis=1)
                jobs['source'] = 'WDI ' + WAGE
            else:
                eligible = informal[informal.sex.eq(sex) & informal.time.isin([y,y+5])]
                both = eligible.pivot(index=['ref_area','source'], columns='time', values='share')
                both = both.reindex(columns=[y,y+5]).dropna().reset_index().sort_values(['ref_area','source'])
                jobs = both.drop_duplicates('ref_area').set_index('ref_area').rename(columns={y:'jobs0',y+5:'jobs1'})
            frames.append(base.join(jobs).rename_axis('code').reset_index().assign(start=y, market=name))
    pd.concat(frames).to_csv(OUT/'jobs_country_inputs.csv', index=False, float_format='%.12g')


def pairs(frame):
    edges = []
    scale = np.array(list(MATCH.values()))
    cov = frame[list(MATCH)].to_numpy()
    jobs = frame.job_gain.to_numpy()
    for i in range(len(frame)):
        difference = (cov[i+1:] - cov[i])/scale
        ok = (abs(difference[:, :-1])<=1).all(axis=1) & (abs(jobs[i+1:]-jobs[i])>=3)
        for offset in np.flatnonzero(ok):
            j = i+1+offset
            edges.append((i,j,np.sum(difference[offset]**2)))
    if not edges:
        return []
    ij = np.array([edge[:2] for edge in edges])
    m = len(edges)
    matrix = csc_matrix((np.ones(2*m),(ij.T.ravel(),np.tile(np.arange(m),2))),shape=(len(frame),m))
    unique = LinearConstraint(matrix,0,1)
    opts = dict(integrality=np.ones(m), bounds=Bounds(0,1), options={'mip_rel_gap':0})
    size = milp(-np.ones(m), constraints=unique, **opts)
    assert size.success
    n = round(-size.fun)
    best = milp(np.array([e[2] for e in edges]), constraints=[unique,LinearConstraint(np.ones(m),n,n)], **opts)
    assert best.success
    return [(i,j) if jobs[i]>jobs[j] else (j,i) for i,j in ij[best.x>.5]]


def analyze():
    d = pd.read_csv(OUT/'jobs_country_inputs.csv')
    d['job_gain'] = d.jobs1-d.jobs0
    d['staff_growth'] = np.log(d.staff2/d.staff1)
    ledger, results, coverage = [], [], []
    from places_pairs import intercept
    for (year, market), group in d.groupby(['start','market']):
        tagged = dict(start=year, market=market)
        pool = group.dropna(subset=[*MATCH,'job_gain','lower1','upper1','lower2','upper2'])
        pool = pool[pool.primary_gain.gt(0)].sort_values('code').reset_index(drop=True)
        records = []
        for i,j in pairs(pool):
            a,b = pool.iloc[i],pool.iloc[j]
            row = dict(**tagged, high=a.code, low=b.code)
            for k in [*MATCH,'job_gain','staff_growth']:
                row[k] = a[k]-b[k]
            for stage in ['lower','upper']:
                row[stage] = (a[stage+'2']-a[stage+'1'])-(b[stage+'2']-b[stage+'1'])
                prior = (a[stage+'1']-a[stage+'0'])-(b[stage+'1']-b[stage+'0'])
                row[stage+'_acceleration'] = row[stage]-prior
            records.append(row)
        p = pd.DataFrame(records)
        used = set(p.high)|set(p.low) if len(p) else set()
        assert len(used)==2*len(p)
        coverage.extend(dict(**tagged, code=r.code, region=r.region, status=(
            'matched' if r.code in used else 'eligible unmatched' if r.code in set(pool.code) else
            'missing field' if pd.isna(r[[*MATCH,'job_gain','lower1','upper1','lower2','upper2']]).any() else
            'no primary gain')) for _,r in group.iterrows())
        ledger.extend(records)
        for stage in ['lower','upper']:
            for spec in ['main','acceleration','staff_recorded','equal_staff_growth']:
                g = p.dropna(subset=['staff_growth']) if len(p) and 'staff' in spec else p
                n = len(g)
                est = lo = hi = np.nan
                if n:
                    values = g[stage+'_acceleration' if spec=='acceleration' else stage]
                    est, lo, hi = intercept(g.assign(y=values), ['staff_growth'] if spec=='equal_staff_growth' else [])
                results.append(dict(**tagged, stage=stage, spec=spec, pairs=n, estimate=est, low=lo, high=hi,
                    larger_gain_pairs=(int((values>0).sum()) if n else 0),
                    mean_jobs_gap=g.job_gain.mean() if n else np.nan,
                    mean_abs_primary_gap=g.primary_gain.abs().mean() if n else np.nan))
    for name,rows in [('pairs',ledger),('results',results),('coverage',coverage)]:
        pd.DataFrame(rows).to_csv(OUT/f'jobs_{name}.csv',index=False,float_format='%.10g')


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--raw', type=Path, default=Path.home()/'overnight-research-local')
    parser.add_argument('--mirror', type=Path, default=Path.home()/'atlas-work-2026-11-23/lead_verify/mirror/data/data')
    parser.add_argument('--from-archive', action='store_true')
    args = parser.parse_args()
    if not args.from_archive:
        build_inputs(args.raw, args.mirror)
    analyze()
