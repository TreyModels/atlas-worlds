"""Run timing, paired changes and observed-data sensitivity on the saved UIS cells."""
from pathlib import Path
from itertools import combinations
import numpy as np
import pandas as pd

out=Path(__file__).resolve().parent
matches=pd.read_csv(out/'matches.csv')
sets={'main':matches.query("design=='main' and rank==1"),'runner_up':matches.query("design=='main' and rank==2"),
      'schooling_only':matches.query("design=='schooling_only' and rank==1")}
main=sets['main']
cases=set(main.case)
codes=sorted({c for m in sets.values() for c in [*m.case,*m.control]})
cells=pd.read_csv(out/'source_cells.csv',keep_default_na=False)
cells['value']=pd.to_numeric(cells.value,errors='coerce')
cells=cells[cells.value.notna()].copy()
years=range(1994,2021)
def save(rows,name):
    pd.DataFrame(rows).to_csv(out/name,index=False,float_format='%.9g')
def missing_run(series):
    best=run=0
    for missing in series.isna():
        run=run+1 if missing else 0
        best=max(best,run)
    return best
coverage=[]; timing=[]; orders=[]; panel={}; status=[]
for source in ['as_published','unflagged_school']:
    for code in codes:
        g=cells[cells.code.eq(code)].copy()
        if source=='unflagged_school':
            g=g[~(g.series.isin(['roll','staff'])&g.flag.ne(''))]
        x=g.pivot(index='year',columns='series',values='value').reindex(index=years,columns=['primary_model','primary_survey','roll','staff','age','duration','free_years'])
        x['occupied']=100*x['roll']/x.age.where(x.age>0)
        x['teachers']=100*x.staff/x.age.where(x.age>0)
        x['pupils_per_teacher']=x['roll']/x.staff.where(x.staff>0)
        for role in ['primary_model','primary_survey']:
            x[role+'_back4']=x[role].shift(-4)
        panel[source,code]=x
        for measure in x.columns:
            span=x.loc[1998:2015,measure]
            coverage.append(dict(source=source,code=code,measure=measure,years_observed=span.count(),
                                 years_missing=span.isna().sum(),longest_missing_run=missing_run(span),
                                 observed_years=' '.join(map(str,span.dropna().index))))
        for baseline in (1998,2000,2002):
            for scale in (.5,1,2):
                events={}
                for var in ['primary_survey_back4','primary_model_back4','primary_survey','primary_model','occupied','teachers']:
                    v=x.loc[baseline:2015,var]
                    initial=v.iloc[0]
                    cut=initial*(1+.1*scale) if var=='teachers' else initial+5*scale
                    later=v.iloc[1:]
                    seen=later[later.ge(cut)]
                    possible=later[later.isna()|later.ge(cut)]
                    lo=possible.index.min() if pd.notna(initial) else np.nan
                    hi=seen.index.min() if pd.notna(initial) else np.nan
                    reason=('no baseline' if pd.isna(initial) else 'observed crossing' if pd.notna(hi)
                            else 'open gaps' if pd.notna(lo) else 'no crossing through 2015')
                    row=dict(source=source,code=code,baseline=baseline,scale=scale,measure=var,
                             initial=initial,threshold=cut,earliest_possible=lo,first_observed=hi,status=reason)
                    timing.append(row);events[var]=row
                for primary in ['primary_survey_back4','primary_model_back4','primary_survey','primary_model']:
                    for a,b in [(primary,'occupied'),(primary,'teachers'),('teachers','occupied')]:
                        if a=='teachers' and primary!='primary_survey_back4':continue
                        A,B=events[a],events[b]
                        label='unresolved'
                        if pd.notna(A['first_observed']) and pd.notna(B['first_observed']):
                            if A['first_observed']<B['earliest_possible']:label=a
                            elif B['first_observed']<A['earliest_possible']:label=b
                            elif A['earliest_possible']==A['first_observed']==B['earliest_possible']==B['first_observed']:label='tie'
                        orders.append(dict(source=source,code=code,baseline=baseline,scale=scale,a=a,b=b,first=label))
changes=[]; market=[]
windows={'early':((1998,2002),(2005,2009)),'late':((2005,2009),(2011,2015)),'full':((1998,2002),(2011,2015))}
def common(series,start,end):
    return pd.concat(series,axis=1).loc[start:end].dropna()
for source in ['as_published','unflagged_school']:
    for design,m in sets.items():
        for pair in m.itertuples():
            a,b=(panel[source,c] for c in [pair.case,pair.control])
            for window,(early,late) in windows.items():
                for var in ['primary_survey_back4','primary_model_back4','primary_survey','primary_model','occupied','teachers','pupils_per_teacher','free_years']:
                    start=common([a[var],b[var]],*early);end=common([a[var],b[var]],*late)
                    dif=end.mean().to_numpy()-start.mean().to_numpy()
                    changes.append(dict(source=source,design=design,case=pair.case,control=pair.control,window=window,
                                 measure=var,early_years=' '.join(map(str,start.index)),late_years=' '.join(map(str,end.index)),
                                 case_change=dif[0],control_change=dif[1],contrast=dif[0]-dif[1]))
            # Every measure and both sides use the very same years. Ratios use mean annual densities.
            cols=['occupied','teachers']
            f=pd.concat([a[cols],b[cols]],axis=1,keys=['case','control'])
            for window,(early,late) in windows.items():
                l=f.loc[slice(*early)].dropna(); r=f.loc[slice(*late)].dropna()
                row=dict(source=source,design=design,case=pair.case,control=pair.control,window=window,
                         early_years=' '.join(map(str,l.index)),late_years=' '.join(map(str,r.index)))
                for member in ['case','control']:
                    ratios=r[member].mean()/l[member].mean()
                    row[member+'_roll_pct']=100*(ratios.occupied-1)
                    row[member+'_staff_pct']=100*(ratios.teachers-1)
                    row[member+'_load_pct']=100*(ratios.occupied/ratios.teachers-1)
                market.append(row)
save(coverage,'coverage.csv');save(timing,'crossings.csv');save(orders,'order.csv')
save(changes,'pair_changes.csv');save(market,'market.csv')
# Pair-specific price check. Colombia's national extension came into force in 2012.
# Compare equal-length pre/post windows and a same-length pre-period on shared actual years.
event=[]
for source in ['as_published','unflagged_school']:
    c=panel[source,'COL'];e=panel[source,'ECU']
    for var in ['occupied','teachers','pupils_per_teacher','primary_survey','free_years']:
        for start,end in [(2006,2008),(2009,2011),(2012,2014)]:
            z=common([c[var],e[var]],start,end)
            event.append(dict(source=source,measure=var,start=start,end=end,years=' '.join(map(str,z.index)),
                         colombia=z.iloc[:,0].mean(),ecuador=z.iloc[:,1].mean(),gap=(z.iloc[:,0]-z.iloc[:,1]).mean()))
save(event,'colombia_fee.csv')
