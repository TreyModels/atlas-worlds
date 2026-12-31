from pathlib import Path
import numpy as np
import pandas as pd
from scipy import linalg,stats
root=Path(__file__).resolve().parent
src=root.parent/'youth-global'
school=root.parent/'completion'
survey=pd.read_csv(school/'uis.csv').query("stage=='upper' and year>=2004 and year<=2026 and code!='USA'").dropna(subset=['reported'])
assert not survey.duplicated(['code','year']).any()
calendar=pd.read_csv(root.parent/'joint/panel.csv.gz').query("stage=='upper' and edition=='nov'").set_index(['code','year'])
market=pd.read_csv(src/'panel.csv.gz').set_index(['code','year'])
labour_lookup=market.youth_u.to_dict()
observed=pd.read_csv(src/'observed.csv.gz').set_index(['code','year','source'])
assert observed.index.is_unique and market.index.is_unique and calendar.index.is_unique
labour=['youth_u','gdp_log','adult_u','reported_u','youth_emp','youth_unemp_pop','youth_lfp']
def schedule(code,s):
    entry=calendar.entry.get((code,s-4))
    dur=calendar.duration.get((code,s-4))
    if pd.isna(entry) or pd.isna(dur) or dur not in range(1,6):return None
    dur=int(dur)
    dates=[s-month for month in range(3,5+dur)]
    records=calendar.reindex([(code,year) for year in dates])
    if not (records.entry.eq(entry)&records.duration.eq(dur)).all():return None
    # Start each of the three birth cohorts in its first year of upper secondary.
    final_age=entry+dur-1
    years=[int(birth+age) for birth in range(int(s-final_age-5),int(s-final_age-2)) for age in range(int(entry),int(entry+dur))]
    return entry,dur,years
rows=[]
for code,tab in survey.groupby('code'):
    tab=tab.sort_values('year').set_index('year')
    for y0,a in tab.iterrows():
        years=tab.index[(tab.index>=y0+3)&(tab.index<=y0+6)]
        if not len(years):continue
        y1=years[0]
        b=tab.loc[y1]
        s0=schedule(code,y0)
        s1=schedule(code,y1)
        if s0 is None or s1 is None or s0[:2]!=s1[:2]:continue
        entry,duration=s0[:2]
        row=dict(code=code,year=y0,end=y1,gap=y1-y0,duration=duration,entry=entry,
                initial=a.reported,change=b.reported-a.reported,model_change=b.modelled-a.modelled,model_initial=a.modelled,
                program0=a.program,program1=b.program,source0=a.source,source1=b.source,
                same=a.program==b.program and a.program!='other',switch=a.program!=b.program,
                separated=min(s1[2])>max(s0[2]),overlap=len(set(s0[2])&set(s1[2])),
                region=market.region.get((code,y0)),income=market.income_group.get((code,y0)))
        for i,(y,s) in enumerate([(y0,s0),(y1,s1)]):
            dates=s[2]
            vals=market.reindex([(code,year) for year in dates])
            for key in labour:
                row[key+str(i)]=vals[key].mean(skipna=False)
            for shift in range(-6,7):
                yvals=np.array([labour_lookup.get((code,year+shift),np.nan) for year in dates])
                row['shift'+str(shift)+'_'+str(i)]=yvals.mean()
            for lag in range(0,12):
                row['lag'+str(lag)+'_'+str(i)]=market.youth_u.get((code,y-lag))
            row['first'+str(i)]=min(dates)
            row['last'+str(i)]=max(dates)
        sources=observed.loc[code].index.get_level_values('source').unique() if code in observed.index.get_level_values(0) else []
        support=[]
        for src_id in sources:
            survey_data=observed.reindex([(code,year,src_id) for year in s0[2]+s1[2]])
            if survey_data.young.isna().any():continue
            n=len(s0[2])
            support.append([src_id,*[z.mean(skipna=False) for z in [survey_data.young.iloc[:n],survey_data.young.iloc[n:],survey_data.adult.iloc[:n],survey_data.adult.iloc[n:]]]])
        row['available_sources']=len(support)
        if len(support)==1:
            row['source'],row['survey0'],row['survey1'],row['survey_adult0'],row['survey_adult1']=support[0]
        rows.append(row)
all_pairs=pd.DataFrame(rows)
z=all_pairs.dropna(subset=['model_initial','model_change']).copy()
assert len(z)==1043 and not z.duplicated(['code','year']).any()
z['signal']=(z.youth_u1-z.youth_u0)/5
z['growth']=z.gdp_log1-z.gdp_log0
z['adult_delta']=z.adult_u1-z.adult_u0
z['survey_signal']=(z.survey1-z.survey0)/5
z['reported_signal']=(z.reported_u1-z.reported_u0)/5
z['survey_excess0']=z.survey0-z.survey_adult0
z['survey_excess1']=z.survey1-z.survey_adult1
z['survey_excess']=(z.survey_excess1-z.survey_excess0)/5
z['survey_adult_signal']=(z.survey_adult1-z.survey_adult0)/5
z['survey_diff']=z.survey_signal-z.signal
z['national']=z.program0.isin(['DHS','MICS'])&z.program1.isin(['DHS','MICS'])
z['same_lfs']=z.program0.isin(['LFS','EU-LFS'])&z.program1.isin(['LFS','EU-LFS'])
z['start_program']=z.program0
z['program_pair']=z.program0+'_'+z.program1
z['gap_year']=z.gap.astype(str)+'_'+z.year.astype(str)
z['region_year']=z.region+'_'+z.year.astype(str)
z['country_program']=z.code+'_'+z.program_pair
z['country_time']=z.year-z.groupby('code').year.transform('mean')
z['identity']=z['program0'].eq(z['program1'])
z['youth_employment']=(z.youth_emp1-z.youth_emp0)/5
z['same_no_covid']=z.end.le(2019)
z['difference']=z.change-z.model_change
z['gap_distinct']=z.gap>z.duration+1
assert z.gap_distinct.equals(z.separated)
z['equivalent_annual']=z.change/z.gap
z['equivalent_signal']=z.signal/z.gap
z['initial_squared']=z.initial**2
z['age_exposure']=z.entry+z.duration-1
z['programme_change']=z.switch.astype(float)
z['interact_program']=z.programme_change*z.signal
z['interact_overlap']=z.overlap*z.signal
z['survey_programme']='Other'
z.loc[z.same_lfs,'survey_programme']='LFS'
z.loc[z.national,'survey_programme']='DHS or MICS'
z.loc[z.program_pair.eq('ECLAC_ECLAC'),'survey_programme']='ECLAC'
z['date_span']=z.end-z.year
x=z.dropna(subset=['signal','growth','region','initial','gap','youth_u0','gdp_log0']).copy()
assert len(x)==1027 and x.code.nunique()==122
factors=['initial','gap','youth_u0','gdp_log0','growth']
results=[]
def fit(name,d,signal='signal',outcome='change',controls=factors,effects=('year',),equal=True):
    q=d.dropna(subset=[signal,outcome,*controls,*effects]).copy()
    if 'code' in effects:q=q[q.groupby('code').year.transform('size')>1]
    k=q.code.nunique()
    if k<12:return
    w=1/q.groupby('code').year.transform('size').to_numpy() if equal else np.ones(len(q))
    cols=np.column_stack([np.ones(len(q)),q[[signal,*controls]].to_numpy(dtype=float),*[pd.get_dummies(q[effect],drop_first=True,dtype=float).to_numpy() for effect in effects]])
    weighted=cols*np.sqrt(w[:,None])
    y=q[outcome].to_numpy()*np.sqrt(w)
    # Remove redundant categorical columns, retaining the leading slope and controls.
    Q,R,P=linalg.qr(weighted,mode='economic',pivoting=True)
    rank=np.linalg.matrix_rank(R)
    keep=sorted(P[:rank])
    assert 1 in keep
    X=weighted[:,keep]
    coefficient=linalg.lstsq(X,y,lapack_driver='gelsy')[0]
    loc=keep.index(1)
    residual=y-X@coefficient
    rhs=np.eye(rank)[:,loc]
    score=X@linalg.solve(X.T@X,rhs,assume_a='pos')*residual
    clusters=pd.Series(score).groupby(q.code.to_numpy()).sum()
    se=np.sqrt((clusters**2).sum()*k/(k-1)*(len(q)-1)/(len(q)-rank))
    beta=coefficient[loc]
    c=stats.t.ppf(.975,k-1)
    results.append(dict(label=name,countries=k,pairs=len(q),rank=rank,beta=beta,se=se,low=beta-se*c,high=beta+se*c,p=2*stats.t.sf(abs(beta/se),k-1)))
    print(name,len(q),k,round(beta,3),round(se,3),flush=True)
    return results[-1]
def resultsfile(filename):
    pd.DataFrame(results).to_csv(root/filename,index=False,float_format='%.9g')
if __name__=='__main__':
    r=fit('replication',x)
    orig=pd.read_csv(src/'completion_results.csv').query("stage=='upper' and source=='reported' and exposure=='youth_u' and scope=='all' and controls=='full'").iloc[0]
    for a,b in [('beta','estimate'),('low','low'),('high','high'),('p','p')]:
        assert np.isclose(r[a],orig[b],rtol=1e-7)
    fit('country_fe',x,effects=('code','year'))
    fit('modelled',x,outcome='model_change')
    fit('modelled_country_fe',x,outcome='model_change',effects=('year','code'))
    fit('modelled_own_lag',x,outcome='model_change',controls=['model_initial',*factors[1:]])
    fit('report_minus_model',x,outcome='difference')
    fit('same',x[x.same])
    fit('distinct',x[x.separated])
    fit('overlap',x[~x.separated])
    fit('same_distinct',x[x.same&x.separated])
    fit('survey',x,signal='survey_signal',controls=['initial','gap','survey0','gdp_log0','growth'])
    fit('national',x,signal='reported_signal',controls=['initial','gap','reported_u0','gdp_log0','growth'])
    print(x.groupby(['program0','program1']).size().sort_values(ascending=False).head(15))
    more=all_pairs.copy()
    more['signal']=(more.youth_u1-more.youth_u0)/5
    more['growth']=more.gdp_log1-more.gdp_log0
    more=more.dropna(subset=['signal','growth','region','initial','gap','youth_u0','gdp_log0'])
    fit('including_missing_modelled',more)
    fit('including_missing_modelled_same',more[more.same])
    fit('including_missing_modelled_FE',more,effects=('year','code'))
    resultsfile('replication.csv')
