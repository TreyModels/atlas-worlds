"""Inspect coverage only. Run with an e736c8e8 Atlas checkout as first argument."""
import sys,hashlib
from pathlib import Path
import pandas as pd
D=Path(__file__).resolve().parent
root=Path(sys.argv[1])
s='research/MASSMECH/sustained-expansion/'
g='research/overnight-research-2026-12-23/mass-schooling-figures/'
files=[s+'history/episodes.csv',g+'entry-validation/annual_registers.csv',g+'upper-tertiary-direction/source.csv.gz',s+'countries/input.csv.gz']
manifest=''.join(hashlib.sha256((root/k).read_bytes()).hexdigest()+'  '+k+'\n' for k in files)
if (D/'SOURCE.sha256').exists(): assert (D/'SOURCE.sha256').read_text()==manifest
else: (D/'SOURCE.sha256').write_text(manifest)
def read(i,cols):
    return pd.read_csv(root/files[i],usecols=cols.split())
events=read(0,'code stage base_year rule indicator horizon calendar_eligible ger_y0 ger_y4 ger_last')
# Reconstruct the exact historical denominator. No new forecast or effect is scored.
cases=events.query("rule=='main' and indicator=='government' and calendar_eligible and horizon==5 and ger_y4>ger_y0 and ger_last==ger_last").copy()
cases=cases[['code','stage','base_year']].assign(t=cases.base_year+4)
assert cases.groupby('stage').size().to_dict()=={'primary':10,'secondary':9,'tertiary':15}
sec=read(1,'code year classification count flag')
sec=sec[sec['count']>0].copy()
sec['segment']=sec.classification+'-'+sec.groupby(['code','classification']).flag.transform(lambda v: v.fillna('').str.contains('b').cumsum()).astype(str)
ter=read(2,'code year entrant flow_segment')
ter=ter[ter.entrant>0].copy()
ter['segment']='ISCED6-'+ter.flow_segment.astype(str)
p=read(3,'code stage year H W real_total population')
p['stage']=p.stage.replace({'upper_secondary':'secondary'})
p['G']=p.real_total.gt(0)&p.population.gt(0)
p['actors']=p.G&p.H.notna()&p.W.notna()
p=p.set_index(['stage','code','year'])
r=[]; b=[]; roster=[]
for stage,df in [('secondary',sec),('tertiary',ter)]:
    years=df.groupby(['code','year']).segment.agg(set).to_dict()
    for q in cases[cases.stage.eq(stage)].itertuples():
        y0=years.get((q.code,q.t),set());y1=years.get((q.code,q.t+5),set())
        r.append((stage,q.code,q.t,q.t+5,','.join(sorted(y0)),','.join(sorted(y1)),bool(y0 and y1),bool(y0&y1)))
    for h in [3,5,10,25]:
        windows=[]
        for (c,t),keys in years.items():
            if t<1998 or t+h>2024 or not keys&years.get((c,t+h),set()):continue
            funding=(stage,c,t) in p.index and bool(p.loc[(stage,c,t),'G'])
            all_three=funding and bool(p.loc[(stage,c,t),'actors'])
            pre=bool(keys&years.get((c,t+h),set())&years.get((c,t-3),set())) and t-3>=1998
            windows.append([c,t,funding,all_three,all_three and pre])
            roster.append([stage,h,c,t,funding,all_three,all_three and pre])
        totals=[len({row[0] for row in windows if row[idx]}) for idx in [0,2,3,4]]
        b.append([stage,h,len(windows),*totals,sum(int(row[4]) for row in windows)])
a=pd.DataFrame(r,columns='level code year4 followup segment_4 segment_end both_dates same_segment'.split())
a.to_csv(D/'reversal_coverage.csv',index=False)
print(a.groupby('level')[['both_dates','same_segment']].sum())
q=pd.DataFrame(b,columns='level years windows systems public_spending three_measures three_plus_prior_entry windows_three_plus_prior'.split())
q.to_csv(D/'coverage.csv',index=False)
pd.DataFrame(roster,columns='level years code t public_spending three_measures three_plus_prior_entry'.split()).sort_values(['level','years','code','t']).to_csv(D/'windows.csv',index=False)
print(q.to_string(index=False))
# Calendar feasibility only. No values, prior outcomes or forecasts used as scores.
w=pd.read_csv(D/'windows.csv').query("three_plus_prior_entry").copy()
w['fold']=w.code.map(lambda c:int(hashlib.sha256(c.encode()).hexdigest(),16)%5)
w['end']=w.t+w.years
rows=[]
for (l,h),group in w.groupby(['level','years']):
    for (year,f),test in group.groupby(['t','fold']):
        train=group[(group.end<=year)&group.fold.ne(f)]
        rows.append([l,h,year,year+h,f,len(test),len(train),train.code.nunique(),len(train)>=40 and train.code.nunique()>=12])
f=pd.DataFrame(rows,columns='level years origin end fold test_rows training_rows training_systems clears_size_screen'.split())
f.to_csv(D/'calendar.csv',index=False)
ok=w.merge(f[f.clears_size_screen],left_on=['level','years','t','fold'],right_on=['level','years','origin','fold'])
print(ok.groupby(['level','years','origin']).code.agg(['nunique','size']))
print(ok.groupby(['level','years']).code.agg(['nunique','size']))
# A stricter calendar, plus numeric income and age support in the candidate benchmark.
controls=pd.read_csv(root/files[3],usecols=['code','stage','year','income','age'])
controls['stage']=controls.stage.replace({'upper_secondary':'secondary'})
eligible=set(controls.loc[(controls.income>0)&(controls.age>0),['stage','code','year']].itertuples(index=False,name=None))
w['base_available']=[all((r.level,r.code,y) in eligible for y in [r.t,r.t-3]) for r in w.itertuples()]
rows=[]
for (l,h),group in w.groupby(['level','years']):
    for lag in (0,1):
        sample=group[group.base_available]
        pool=[]
        for r in sample.itertuples():
            n=sample[(sample.end<=r.t-lag)&sample.fold.ne(r.fold)]
            if n.code.nunique()>=12 and len(n)>=40:
                pool.append((r.t,r.code))
        rows.append([l,h,lag,len(sample),sample.code.nunique(),len(pool),len(set(c for t,c in pool)),','.join(str(t) for t in sorted(set(t for t,c in pool)))])
r=pd.DataFrame(rows,columns='level years training_delay windows systems eligible_windows eligible_systems origins'.split())
r.to_csv(D/'calendar_sensitivity.csv',index=False)
print(r.to_string(index=False))
