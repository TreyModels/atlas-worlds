from timing import *
from scipy.stats import binomtest
from pathlib import Path
out=Path('matched')
rows=[]
summary=[]
for st in levels:
    d=series(st,3)
    for name,z in subsets(d).items():
        for definition,lab in [('share shift','shift'),('count shift','count_shift'),('large shift','strong')]:
            for start,stop in [(2001,2018),(2004,2018),(2007,2018)]:
                b=z[z.year.between(start,stop)]
                n=0
                for code,q in b.groupby('code'):
                    if len(q)!=stop-start+1:continue
                    q=q.sort_values('year')
                    # Separate ongoing expansions from first observed new episodes.
                    n+=1
                    s=q.school_expands
                    e=q[lab]
                    a=s.iloc[0]
                    h=e.iloc[0]
                    first_school=int(q.loc[s,'year'].iloc[0]) if s.any() else np.nan
                    first_shift=int(q.loc[e,'year'].iloc[0]) if e.any() else np.nan
                    if not s.any():order='no schooling rise'
                    elif not e.any():order='no shift'
                    elif first_shift+3<=first_school:order='shift first'
                    elif first_school+3<=first_shift:order='school first'
                    else:order='overlap'
                    rows.append(dict(stage=st,sample=name,definition=definition,origin=start,end=stop,code=code,
                       school_start=first_school,shift_start=first_shift,school_ongoing=a,shift_ongoing=h,order=order))
                if not n:continue
                f=pd.DataFrame(rows[-n:])
                for sample,v in [('all first observations',f),('both initially inactive',f[~f.school_ongoing&~f.shift_ongoing])]:
                    if v.empty:continue
                    s=(v.order=='school first').sum()
                    j=(v.order=='shift first').sum()
                    b0=(v.order=='overlap').sum()
                    summary.append(dict(stage=st,sample=name,definition=definition,origin=start,end=stop,rule=sample,
                        countries=len(v),school_first=s,shift_first=j,overlap=b0,neither_or_one=len(v)-s-j-b0,
                        p=binomtest(s,s+j).pvalue if s+j else np.nan))
pd.DataFrame(rows).to_csv(out/'episode_dates.csv',index=False)
df=pd.DataFrame(summary)
df.to_csv(out/'episodes.csv',index=False)
print(df.query("stage=='upper_completion' and origin==2001 and sample in ['all','low','middle'] and definition in ['share shift','count shift']")[['sample','definition','rule','countries','school_first','shift_first','overlap','neither_or_one']].to_string(index=False))
# Compare the earlier labour shift across school expansion and non-expansion periods.
moment=[]
for st in levels:
    for h in [3,5]:
        d=series(st,h)
        d['before_shift']=(d.farm_share_prior<0)&(d.wage_share_prior>0)
        d['before_counts']=(d.farm_growth_prior<0)&(d.wage_growth_prior>0)
        d['after_shift']=(d.farm_share_after<0)&(d.wage_share_after>0)
        d['after_counts']=(d.farm_growth_after<0)&(d.wage_growth_after>0)
        d['lead_shift']=(d.farm_share_lead<0)&(d.wage_share_lead>0)
        d['lead_counts']=(d.farm_growth_lead<0)&(d.wage_growth_lead>0)
        d=d.dropna(subset=[k+'_'+v for k in ['farm_share','wage_share','farm_growth','wage_growth'] for v in ['lead','prior','after']])
        for s,z in subsets(d).items():
            z=z.copy()
            z['arm']=np.select([z.school_expands,z.school_flat],[3,2],np.nan)
            for method in ['levels','trend','labour']:
                a=match(z,(3,2),adjust=method)
                if a.empty:continue
                for y,label in [('shift','shares'),('counts','counts')]:
                    t=a.copy()
                    for x,period in [('before','prior'),('after','after'),('lead','lead')]:
                        t[label+'_'+period]=100*t[x+'_'+y]
                    t[label+'_during']=100*t['shift' if y=='shift' else 'count_shift']
                    t=t.rename(columns={label+'_'+v:label+'_'+v for v in ['prior','after','lead','during']})
                    moment+=analyze(t,(3,2),dict(stage=st,horizon=h,sample=s,design='timing',variant=method,arms='32',direction='schooling then labour'),[label])
mm=pd.DataFrame(moment)
mm.to_csv(out/'shift_frequency.csv',index=False)
print(mm.query("stage=='upper_completion' and horizon==3 and sample in ['low','middle','all'] and variant=='levels'")[['sample','outcome','min_country','both_prior','growth_only_prior','both_after','growth_only_after','change','change_lo','change_hi']].round(2).to_string(index=False))
