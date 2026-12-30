"""DHS/MICS primary to lower secondary. One national observation per year.
Main rule: prefer DHS in ties; repeat with MICS priority. All five fifths
and both levels must have finite rates and bases >=50. Keep every triple
of consecutive eligible years. Estimate the same log-odds slopes as odds.py.
"""
from pathlib import Path
import hashlib
import pandas as pd
import numpy as np
from scipy.special import logit
from scipy.stats import t
path=Path.home()/'overnight-research-local/upper-secondary-mechanisms-dec26/wide_apr2026.csv'
assert hashlib.sha256(path.read_bytes()).hexdigest()=='0743ca6887a7f4e2e70cb199b4e389e170257817bdca6635cd71c099b6e61798'
codes=['comp_prim_1524','comp_lowsec_1524']
d=pd.read_csv(path,encoding='latin1',usecols=['survey','iso_code','year','wealth','category']+[c+s for c in codes for s in ['_m','_no']],low_memory=False)
d=d.query("category=='Wealth' and survey in ['DHS','MICS']").copy()
d['q']=d.wealth.str[-1].astype(int)
d=d.drop_duplicates(['survey','iso_code','year','q'],keep=False)
records=[]
for (iso,year,program),g in d.groupby(['iso_code','year','survey']):
    g=g.set_index('q').reindex(range(1,6))
    p=g[[c+'_m' for c in codes]].values.T
    n=g[[c+'_no' for c in codes]].values.T
    if not np.isfinite(p).all() or not np.all(n>=50):continue
    assert ((p>=0)&(p<=1)).all()
    records.append(dict(iso=iso,year=int(year),program=program[0],p=p,z=logit((p*n+.5)/(n+1))))
dates=pd.DataFrame(records)
print('ties',dates[dates.duplicated(['iso','year'],False)][['iso','year','program']].to_string(index=False))
dates[["iso","year","program"]].to_csv("combined_dates.csv",index=False)
print('countries',dates.groupby('iso').size().ge(3).sum())
for iso,g in dates.groupby('iso'):
 if g.year.nunique()>=3 and g.program.nunique()>1:print(iso,' '.join(str(r.year)+r.program for r in g.itertuples()))
assert not dates.duplicated(['iso','year']).any()
def window(a,b,c):
    t1=b.year-a.year
    t2=c.year-b.year
    u=(b.z-a.z)/t1
    v=(c.z-b.z)/t2
    return dict(iso=a.iso,first=a.year,middle=b.year,last=c.year,sequence=a.program+b.program+c.program,
        first_switch=int(a.program!=b.program),second_switch=int(b.program!=c.program),t1=t1,t2=t2,
        bottom=a.p[0,:3].mean()*10,rich=a.p[0,4]*10,upper=a.p[1,4]*10,
        catch=u[0,:3].mean()-u[0,4],**{f'Q{j+1}':x for j,x in enumerate(v[1]-u[1])})
def windows(d):
    rows=[]
    for iso,g in d.groupby('iso'):
        z=list(g.sort_values('year').itertuples())
        rows.extend(window(*triple) for triple in zip(z,z[1:],z[2:]))
    return pd.DataFrame(rows)
allw=windows(dates)
same=windows(dates[dates.program=='D'])
base=pd.read_csv('odds_windows.csv').query("pair=='primary-lower' and exposure=='odds' and quintile==5")
assert np.allclose(same.Q5,base.acceleration)
assert np.allclose(same.catch,base.catchup)
allw.to_csv('combined_windows.csv',index=False)
print(allw.groupby('sequence').size())
print('new',sorted(set(allw.iso)-set(same.iso)))
print('switch',allw.query('first_switch+second_switch>0')[['iso','first','middle','last','sequence','catch','Q1','Q5']].round(3).to_string(index=False))
def estimate(name,g,extra=[]):
    cols=['catch','bottom','rich','upper','first','t1','t2']+extra
    X=np.column_stack([np.ones(len(g)),g[cols]])
    n,k=X.shape
    m=g.iso.nunique()
    if n<=k or np.linalg.matrix_rank(X)<k:return []
    inv=np.linalg.pinv(X)
    y=g[[f'Q{i}' for i in range(1,6)]].values
    y=np.column_stack([y,y[:,4]-y[:,0]])
    beta=inv@y
    scores=pd.DataFrame(inv[1,:,None]*(y-X@beta)).groupby(g.iso.values).sum()
    se=np.sqrt((scores**2).sum().values*m/(m-1)*(n-1)/(n-k))
    half=t.ppf(.975,m-1)*se
    return [dict(sample=name,n=n,countries=m,group=label,slope=b,lo=b-h,hi=b+h) for label,b,h in zip(['Q1','Q2','Q3','Q4','Q5','Q5-Q1'],beta[1],half)]
switch=allw[allw.sequence.str.len().eq(3)&~allw.sequence.isin(['DDD','MMM'])]
common=sorted(set(same.iso)&set(switch.iso))
out=[]
for name,g,extra in [
 ('DHS',same,[]),('combined',allw,[]),('no_switch',allw.query("sequence in ['DDD','MMM']"),[]),
 ('switch',switch,[]),('combined_controls',allw,['first_switch','second_switch']),
 ('combined_no_NPL',allw.query("iso!='NPL'"),[]),('combined_gap2',allw.query("t1>=2 and t2>=2"),[]),
 ('combined_gap3',allw.query("t1>=3 and t2>=3"),[]),
 ('clean',allw.query("t1>=3 and t2>=3 and iso!='NPL'"),[]),
 ('common_DHS',same[same.iso.isin(common)],[]),('common_combined',allw[allw.iso.isin(common)],[]),
 ('common_switch',switch[switch.iso.isin(common)],[])]:
    out.extend(estimate(name,g,extra))
f=pd.DataFrame(out)
f.to_csv('combined_results.csv',index=False)
print(f.pivot(index=['sample','n','countries'],columns='group',values='slope').round(3).to_string())
print(f.query("group in ['Q5','Q5-Q1'] and sample in ['combined','switch','combined_controls','combined_gap3','combined_no_NPL']").round(3).to_string(index=False))
# Programme-sensitive comparisons on matched countries, and leave-country-out.
# The seven newly covered countries are too few for the adjusted specification.
checks=[]
raw_results=[]
for name,g in [('combined',allw),('switch',switch),('DHS',same),('new',allw[~allw.iso.isin(same.iso)]),('common_DHS',same[same.iso.isin(common)]),('common_switch',switch[switch.iso.isin(common)])]:
    y=g[[f'Q{i}' for i in range(1,6)]].values
    x=g['catch'].values
    raw=np.polyfit(x,y,1)[0]
    print(name,'raw',raw.round(3),'spread',round(raw[-1]-raw[0],3))
    raw_results.append(dict(sample=name,n=len(g),countries=g.iso.nunique(),**{f'Q{i+1}':v for i,v in enumerate(raw)},spread=raw[-1]-raw[0]))
    if name=='new':continue
    for iso in g.iso.unique():
        z=estimate(name,g[g.iso!=iso])
        for row in z:checks.append(dict(excluded=iso,**row))
pd.DataFrame(raw_results).to_csv('combined_raw.csv',index=False)
jack=pd.DataFrame(checks)
jack.to_csv('combined_leave_one.csv',index=False)
print(jack.query("group in ['Q5','Q5-Q1']").groupby(['sample','group']).slope.agg(['min','max']).round(3))
# Compare matched endpoints where the two programmes give different middle dates.
alt=[]
for a in same.itertuples():
    candidates=dates[(dates.iso==a.iso)&(dates.program=='M')&dates.year.between(a.first+1,a.last-1)]
    for b in candidates.itertuples():
        x=dates[(dates.iso==a.iso)&(dates.year==a.first)].iloc[0]
        z=dates[(dates.iso==a.iso)&(dates.year==a.last)].iloc[0]
        row=window(x,b,z)
        alt.append(dict(iso=a.iso,first=a.first,last=a.last,dhs_middle=a.middle,mics_middle=b.year,catch_dhs=a.catch,catch_mics=row['catch'],**{f'{q}_{s}':v for q in ['Q1','Q2','Q3','Q4','Q5'] for s,v in [('dhs',getattr(a,q)),('mics',row[q])]}))
alt=pd.DataFrame(alt)
alt.to_csv('combined_middle.csv',index=False)
print(alt[['iso','first','last','dhs_middle','mics_middle','catch_dhs','catch_mics','Q5_dhs','Q5_mics']].round(2).to_string(index=False))
print('MICS middle vs DHS',len(alt),alt.iso.nunique())
print('single year',allw.query('t1==1 or t2==1').iso.tolist())
# Compare slopes on the same countries using paired country jackknife.
# Dates necessarily differ; differences do not isolate a programme effect.
def slopes(g):
    x=np.column_stack([np.ones(len(g)),g[['catch','bottom','rich','upper','first','t1','t2']]])
    y=g[['Q1','Q2','Q3','Q4','Q5']].values
    b=np.linalg.lstsq(x,y,rcond=None)[0][1]
    return np.r_[b,b[4]-b[0]]
a=same[same.iso.isin(common)]
b=switch[switch.iso.isin(common)]
diff=slopes(b)-slopes(a)
loo=np.array([slopes(b[b.iso!=i])-slopes(a[a.iso!=i]) for i in common])
se=np.sqrt((len(common)-1)*loo.var(axis=0))
half=t.ppf(.975,len(common)-1)*se
test=pd.DataFrame(dict(group=['Q1','Q2','Q3','Q4','Q5','Q5-Q1'],difference=diff,lo=diff-half,hi=diff+half))
test.to_csv('combined_paired.csv',index=False)
print(test.round(3))
print('sign changes',((alt.catch_dhs*alt.catch_mics)<0).sum(),((alt.Q5_dhs*alt.Q5_mics)<0).sum())
print('gaps 3 no Nepal')
print(pd.DataFrame(estimate('clean',allw.query("t1>=3 and t2>=3 and iso!='NPL'"))).round(3))
