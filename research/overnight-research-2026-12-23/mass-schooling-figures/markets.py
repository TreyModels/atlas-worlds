"""Compare urbanization, survey formality and wage employment with four schooling stages."""
import argparse
import hashlib
import json
from pathlib import Path

import numpy as np
import pandas as pd
from scipy.stats import pearsonr
from textbook_audit import OUT, STAGES, WAGE, estimate, extract, wdi

EXPOSURES = ['urban', 'formal', 'wage']
NAMES = dict(zip(STAGES, ['primary', 'lower_secondary', 'upper_secondary', 'tertiary']))


def window(panel, years, prefix):
    d = panel.reindex(columns=years).dropna()
    if isinstance(d.index, pd.MultiIndex):
        # Same survey at all dates. Prefer the same source ordering as economy.py.
        d = d.sort_index().groupby(level=0).first()
    return d.set_axis([prefix + str(i) for i in range(len(years))], axis=1)


def fit(d, x, y, controls):
    f = d.assign(x=x, y=y)[['code', 'year', 'x', 'y', *controls]].dropna()
    f = f[f.groupby('code').code.transform('size') >= 2]
    coverage = dict(systems=f.code.nunique(), windows=len(f), first=f.year.min(), last=f.year.max())
    if len(f) < 45 or coverage['systems'] < 15:
        return coverage
    return dict(**estimate(f, controls, True), first=coverage['first'], last=coverage['last'])


def persistence(panels):
    # Did falls in the pay premium matter less where formal work was common?
    wages=pd.read_csv(OUT.parent/'surplus-actors-dec26/modern_windows.csv.gz')
    wages=wages.query("actor=='family' and measure=='prior_wage_gap_change' and h==5 and future==5 and outcome=='tertiary_ger' and x!=0").copy()
    wages['school_start']=wages.baseline-wages.y_pre
    wages['fell']=wages.x.lt(0).astype(float)
    assert not wages.duplicated(['code','year']).any()
    for market in ['urban','formal']:
        anchors=[]
        for year in sorted(wages.year.unique()):
            a=window(panels[market],[year-5],market).rename_axis('code').reset_index()
            anchors.append(a.assign(year=year))
        wages=wages.merge(pd.concat(anchors),how='left',on=['code','year'],validate='one_to_one')
    fits, cells, checks=[],[],[]
    for market in ['urban','formal']:
        for support in ['available','common']:
            required=[market+'0'] if support=='available' else ['urban0','formal0']
            d=wages.dropna(subset=required+['y','income','school_start']).copy()
            d=d[d.groupby('code').code.transform('size')>=2]
            # Ten percentage points. Include both component terms.
            d['market_ten']=(d[market+'0']-50)/10
            d['interaction']=d.fell*d.market_ten
            tags=dict(market=market,support=support,systems=d.code.nunique(),windows=len(d))
            if len(d)>=45 and d.code.nunique()>=15:
                q=d[['code','year','y','market_ten','fell','school_start','income','interaction']].rename(columns={'interaction':'x'})
                fits.append(dict(market=market,support=support,**estimate(q,['market_ten','fell','school_start','income'],False)))
                if market=='formal' and support=='common':
                    base=['market_ten','fell','school_start','income']
                    groups=q.groupby('code').market_ten
                    q['by_country']=q.fell*groups.transform('mean')
                    q['within']=q.fell*(q.market_ten-groups.transform('mean'))
                    for var,other in [('by_country','within'),('within','by_country')]:
                        checks.append(dict(spec='split_'+var,**estimate(q.assign(x=q[var]),base+[other],False)))
                    q['narrowing_size']=-d.x/10
                    checks.append(dict(spec='continuous_per_10_log_point_narrowing',**estimate(q.assign(x=q.market_ten*q.narrowing_size),['narrowing_size','market_ten','school_start','income'],False)))
                    for code in sorted(q.code.unique()):
                        checks.append(dict(spec='omit_'+code,**estimate(q[q.code.ne(code)],base,False)))
                    for origin in range(5):
                        sub=q[q.year.mod(5).eq(origin)]
                        sub=sub[sub.groupby('code').code.transform('size')>=2]
                        if sub.code.nunique()>=10 and len(sub)>=30:
                            checks.append(dict(spec='every_fifth_origin_'+str(origin),**estimate(sub,base,False)))

            else:
                fits.append(tags)
            for (fell,above),g in d.groupby([d.fell,d[market+'0'].ge(50)]):
                cells.append(dict(market=market,support=support,premium_fell=bool(fell),market_share_ge_50=bool(above),
                                  systems=g.code.nunique(),windows=len(g),share_expanding=g.y.gt(0).mean(),median_next_change=g.y.median()))
    for df,name in [(fits,'markets_premium_interaction'),(cells,'markets_premium_cells'),(checks,'markets_premium_checks')]:
        pd.DataFrame(df).to_csv(OUT/(name+'.csv'),index=False,float_format='%.7g')


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--raw', type=Path, default=Path.home()/'overnight-research-local')
    parser.add_argument('--mirror', type=Path, required=True)
    args = parser.parse_args()
    base = args.raw/'global-goals-dec26'
    surveys = pd.read_csv(base/'informal.csv.gz')
    surveys = surveys[surveys.sex.eq('SEX_T') & surveys.source.str.startswith(('BA:', 'BB:'))
                      & surveys.obs_status.isna() & surveys.obs_value.between(0, 100)].copy()
    surveys['value'] = 100-surveys.obs_value
    panels = {}
    for name, sector in [('formal','ECO_SECTOR_TOTAL'), ('formal_nonag','ECO_SECTOR_NAG')]:
        panels[name] = surveys[surveys.classif1.eq(sector)].pivot(index=['ref_area','source'], columns='time', values='value')
    panels['wage'] = wdi(args.raw, WAGE)
    for name, stem in [('urban','urban'), ('income','gdppc_log')]:
        frame = pd.DataFrame(json.loads((args.mirror/(stem+'.json')).read_text()), columns=['code','year','value'])
        panels[name] = frame.pivot(index='code', columns='year', values='value')
    panels['income'] = np.log(panels['income'].where(panels['income'] > 0))
    meta = json.loads((args.mirror/'meta.json').read_text())
    regions = {k:v['region'].strip() for k,v in meta.items() if v['region'].strip()!='Aggregates'}
    archive = args.raw/'comparative-transitions-dec26/sdg202611.zip'
    school = extract(archive, 'SDG_DATA_NATIONAL.csv', STAGES)
    between, lagged, members, influence = [], [], [], []
    for key, name in NAMES.items():
        fixed = window(school[key], [2015], 's')
        for market in EXPOSURES+['income']:
            fixed = fixed.join(window(panels[market], [2015], market), how='outer')
        fixed = fixed.loc[fixed.index.isin(regions)]
        for support in ['available','common']:
            for market in EXPOSURES:
                f = (fixed if support=='available' else fixed.dropna()).loc[:, ['s0',market+'0','income0']].dropna()
                x,y = f[market+'0'],f.s0
                z = np.column_stack([np.ones(len(f)),f.income0])
                for label, xy in [('raw',f[[market+'0','s0']].to_numpy()),('income_adjusted',np.column_stack([x,y])-z@np.linalg.lstsq(z,np.column_stack([x,y]),rcond=None)[0])]:
                    corr = pearsonr(*xy.T).statistic
                    between.append(dict(stage=name,market=market,support=support,spec=label,systems=len(f),r=corr))
        frames = []
        for year in range(1998,2022):
            dates=[year-3, year, year+3]
            f=window(school[key],dates,'s')
            for market in EXPOSURES+['formal_nonag']:
                f=f.join(window(panels[market],dates,market),how='left')
            f=f.join(window(panels['income'],dates[:1],'income'),how='left')
            frames.append(f.loc[f.index.isin(regions)].rename_axis('code').reset_index().assign(year=year))
        panel=pd.concat(frames,ignore_index=True)
        for market in EXPOSURES+['formal_nonag']:
            for support in ['available','common']:
                k = EXPOSURES if support=='common' else []
                cols = list(dict.fromkeys(['s0','s1','s2','income0',*[m+str(t) for m in [market,*k] for t in range(3)]]))
                d=panel.dropna(subset=cols).copy()
                d=d[d.groupby('code').code.transform('size')>=2]
                d['market_change']=d[market+'1']-d[market+'0']
                d['school_change']=d.s1-d.s0
                for region,g in d.groupby(d.code.map(regions)):
                    members.append(dict(stage=name,market=market,support=support,region=region,systems=g.code.nunique(),windows=len(g),codes=' '.join(sorted(g.code.unique()))))
                for direction in ['market_first','school_first']:
                    a,b=(market,'s') if direction=='market_first' else ('s',market)
                    x=d[a+'1']-d[a+'0']
                    y=d[b+'2']-d[b+'1']
                    for spec in ['early','anchor','joint_early']:
                        if spec=='joint_early' and (support!='common' or market not in ['formal','urban'] or direction!='market_first'):
                            continue
                        controls=[a+'0',b+('1' if spec=='anchor' else '0'),'income0']
                        if spec=='joint_early':
                            other='formal' if market=='urban' else 'urban'
                            d['other_change']=d[other+'1']-d[other+'0']
                            controls += [other+'0','other_change']
                        if market=='formal' and support=='available' and spec=='early' and name=='primary':
                            for country in sorted(d.code.unique()):
                                keep=d.code.ne(country)
                                influence.append(dict(direction=direction,removed=country,**fit(d[keep],x[keep],y[keep],controls)))
                        lagged.append(dict(stage=name,market=market,support=support,direction=direction,spec=spec,**fit(d,x,y,controls)))
    results=pd.DataFrame(lagged)
    primary=results.support.eq('available') & results.spec.eq('early') & results.market.isin(EXPOSURES)
    for direction in ['market_first','school_first']:
        mask=primary & results.direction.eq(direction)
        p=results.loc[mask,'p_slope_zero'].fillna(1).sort_values()
        results.loc[p.index,'holm_p_12']=(p*np.arange(len(p),0,-1)).cummax().clip(upper=1)
    for df,filename in [(results,'markets_timing'),(pd.DataFrame(between),'markets_2015'),(pd.DataFrame(members),'markets_coverage'),(pd.DataFrame(influence),'markets_primary_influence')]:
        df.to_csv(OUT/(filename+'.csv'),index=False,float_format='%.7g')
    persistence(panels)
    files=[archive,base/'informal.csv.gz',base/(WAGE+'.zip'),*[args.mirror/n for n in ['urban.json','gdppc_log.json','meta.json']]]
    (OUT/'markets_inputs.json').write_text(json.dumps({p.name:hashlib.sha256(p.read_bytes()).hexdigest() for p in files},indent=2)+'\n')


if __name__=='__main__':
    main()
