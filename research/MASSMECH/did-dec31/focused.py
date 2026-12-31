from did import *
import warnings
warnings.filterwarnings("ignore",category=FutureWarning)
from scipy.stats import t
out=[]
d=s.pivot(index=['code','year'],columns='stage')
x=x.set_index(['code','year'])
# Use exact lagged durations, and treat a change in stage boundaries as a separate exposure.
for base,target in [('primary','lower'),('primary','upper'),('lower','upper')]:
    d0=d['enrolment'][base]
    d1=d['enrolment'][target]
    z=pd.DataFrame(index=d.index)
    z['region']=d.region[base]
    z['log_income']=d.log_income[base].groupby('code').shift(1)
    z['baseline']=(d1-d0).groupby('code').shift(1)
    z['before']=z.baseline-(d1-d0).groupby('code').shift(4)
    z['after']=(d1-d0).groupby('code').shift(-2)-z.baseline
    z['baseline_primary']=d0.groupby('code').shift(1)
    z['baseline_secondary']=d1.groupby('code').shift(1)
    z['first_stage']=d.grade_start[target].groupby('code').shift(1)
    z['last_stage']=d.grade_end[target].groupby('code').shift(1)
    z['constant']=d.underlying[base]&d.underlying[target]
    z['no_flags']=~(d.flagged[base]|d.flagged[target])
    z['no_flags']=z.no_flags.groupby('code').transform(lambda a:a.rolling(7).sum().shift(-2).eq(7))
    z['base_trend']=d0.groupby('code').shift(1)-d0.groupby('code').shift(4)
    z['target_trend']=d1.groupby('code').shift(1)-d1.groupby('code').shift(4)
    z=z.join(x,how='inner').reset_index().rename(columns={'year':'t'})
    z=z[(z.policy=='stable')|(z.COMP_delta>0)].copy()
    z['treated']=z.COMP_delta>0
    for variant in ['all','stable_boundaries','no_flags','same_boundary','pretrend_match','nonpandemic']:
        g=z.copy()
        if variant!='all':g=g[g.constant]
        if variant=='no_flags':g=g[g.no_flags]
        if variant=='nonpandemic':g=g[g.t<2018]
        if variant in ['same_boundary','pretrend_match']:
            g=g[g.COMP_old.between(g.first_stage,g.last_stage-1)]
        if variant=='pretrend_match':
            # Baseline income, both levels and change BEFORE policy reporting.
            g=g.dropna(subset=['baseline','before','after','log_income'])
            events=[]
            for r in g[g.treated].itertuples():
                a=g[(~g.treated)&(g.t==r.t)&(g.COMP_old==r.COMP_old)].copy()
                if a.empty:continue
                dist=((a.log_income-r.log_income)/100)**2
                for y in ['baseline_primary','baseline_secondary','base_trend','target_trend']:
                    dist+=((a[y]-getattr(r,y))/(20 if 'baseline' in y else 5))**2
                a['dist']=dist
                a=a.nsmallest(3,'dist')
                if a.dist.min()>9:continue
                events.append(dict(case=r.code,year=r.t,controls=' '.join(a.code),effect=r.after-a.after.mean(),placebo=r.before-a.before.mean(),distance=a.dist.mean()))
            if events:
                a=pd.DataFrame(events)
                a['pair']=target+'_'+base
                out.append(a)
            continue
        run(g,'compulsory',target+'_'+base,'enrolment',variant,variants=('calendar','matched'))
    # Raw annual event profiles on one balanced sample.
    for year in range(-4,3):
        z0=z.copy()
        z0['full']=(d1-d0).groupby('code').transform(lambda x:x.rolling(7).count().shift(-2).eq(7)).reindex(pd.MultiIndex.from_arrays([z.code,z.t])).values
        series=(d1-d0).groupby('code').shift(-year)-(d1-d0).groupby('code').shift(1)
        z0['after']=series.reindex(pd.MultiIndex.from_arrays([z.code,z.t])).values
        z0=z0[z0.full&z0.constant&(z0.t<2018)&z0.before.notna()&z0.after.notna()]
        run(z0,'profile',target+'_'+base,'enrolment',str(year),variants=('calendar',))
pd.DataFrame(results).to_csv('focused.csv',index=False)
pd.concat(out).to_csv('pretrend_matches.csv',index=False)
