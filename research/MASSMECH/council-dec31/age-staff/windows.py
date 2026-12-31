"""Construct three-year changes across age and level denominators."""
from pathlib import Path
import pandas as pd
import numpy as np
out=Path(__file__).resolve().parent
d=pd.read_csv(out/'annual.csv.gz',low_memory=False)
v=pd.read_csv(out.parent/'vintages/windows.csv.gz').query("status=='pause'")[['code','stage','t','edition']]
v=v.rename(columns={'t':'year'}).assign(pause=True)
orig=pd.read_csv(out.parent/'age-attendance/histories.csv.gz').query("pause==1 and main")[['code','stage','t']].rename(columns={'t':'year'}).assign(original=True)
years=pd.read_csv(out.parent/'years/windows.csv.gz').query("h==3 and flat and gain")[['edition','code','year','prepeat','pnonrepeat']]
years['stage']='lower'
years['years']=True
rows=[]
for (ed,stage),g in d.groupby(['edition','stage']):
    g=g.sort_values(['code','year']).copy()
    x=g[['code','stage','edition','year','entry','duration','age','roll','net','staff','ptr','professional','private','public']].copy()
    q=g.groupby('code')
    x['stable']=True
    x['clean']=True
    for lag in range(4):
        for field in ['entry','duration']:
            x['stable'] &= g[field]==q[field].shift(lag)
        x['clean'] &= q.staff_clean.shift(lag).eq(True)
    x['eligible']=x.stable&g.valid&q.valid.shift(3).eq(True)
    x['ownership']=g.ownership&q.ownership.shift(3).eq(True)&x.eligible
    x['ownership_clean']=x.ownership&g.ownership_clean&q.ownership_clean.shift(3).eq(True)
    x['verified_prof']=g.verified_prof.eq(True)&q.verified_prof.shift(3).eq(True)&x.eligible
    x['verified_ptr']=g.ptr_match.eq(True)&q.ptr_match.shift(3).eq(True)&x.eligible
    x['any0']=q.age_count.shift(3)
    x['roll0']=q.roll.shift(3)
    x['age0']=q.age.shift(3)
    x['ptr0']=q.ptr.shift(3)
    x['net0']=q.net.shift(3)
    x['gross0']=q.gross.shift(3)
    x['staff0']=q.staff.shift(3)
    x['dnet']=g.net-x.net0
    x['dgross']=g.gross-x.gross0
    x['dprof']=g.professional-q.professional.shift(3)
    x['dprivate']=g.private-q.private.shift(3)
    x['dpublic']=g.public-q.public.shift(3)
    for col in ['age','roll','staff','age_count','ptr','qualified_count','private_count','public_count']:
        v1=g[col].where(g[col]>0)
        v0=q[col].shift(3).where(q[col].shift(3)>0)
        x['log_'+col]=100*np.log(v1/v0)
        x['count_'+col]=100*(g[col]-q[col].shift(3))/x.age0
    x['log_staff_before']=100*np.log(x.staff0/q.staff.shift(6))
    x['log_staff_after']=100*np.log(q.staff.shift(-3)/g.staff)
    x['log_roll_before']=100*np.log(x.roll0/q.roll.shift(6))
    x['log_age_before']=100*np.log(x.age0/q.age.shift(6))
    x['log_any_before']=100*np.log(x.any0/q.age_count.shift(6))
    x['log_roll_after']=100*np.log(q.roll.shift(-3)/g.roll)
    x['stable_timing']=x.eligible
    for k in range(-3,7):
        for col in ['entry','duration']:
            x['stable_timing'] &= g[col]==q[col].shift(k)
    x['stable_timing'] &= q.valid.shift(6).eq(True)&q.valid.shift(-3).eq(True)
    x['age_flat']=x.count_age.abs()<=3
    x['gain']=x.dnet>=3
    x['flat_net']=x.dnet.abs()<=1
    x['rise']=x.log_roll>0
    x['any_grows']=x.log_age_count>0
    x['teacher_grows']=100*(x.log_staff>0)
    x['ptr_down']=100*(x.log_ptr<0)
    x['qualified_grows']=100*(x.log_qualified_count>0)
    x['prof_lower']=100*(x.dprof<0)
    x['staff_per_age']=x.log_staff-x.log_age
    x['staff_per_child']=x.log_staff-x.log_age_count
    x['extreme']=x[['log_staff','log_roll','log_age_count']].abs().max(axis=1)>100*np.log(1.25)
    x['gap']=x.log_roll-x.log_age_count
    x['differential']=x.count_roll-x.count_age_count
    x['count_qualified']=x['count_qualified_count']
    x['count_unqualified']=x.count_staff-x.count_qualified
    x['share_accounted']=x.count_private_count+x.count_public_count
    rows.append(x[x.eligible])
a=pd.concat(rows,ignore_index=True)
a=a.merge(v,on=['code','stage','year','edition'],how='left',validate='1:1')
a=a.merge(orig,on=['code','stage','year'],how='left',validate='m:1')
a=a.merge(years,on=['code','stage','year','edition'],how='left',validate='1:1')
for key in ['pause','original','years']:a[key]=a[key].eq(True)
a['original']=a.original&a.edition.eq('feb')
a['both']=a.groupby(['stage','code','year']).edition.transform('size')==2
assert np.allclose(a.log_ptr,a.log_roll-a.log_staff)
assert np.allclose(a.loc[a.ownership,'share_accounted'],a.loc[a.ownership,'count_roll'],atol=.03)
a.to_csv(out/'windows.csv.gz',index=False,compression={'method':'gzip','mtime':0})
print(a.groupby(['edition','stage']).agg(countries=('code','nunique'),windows=('code','size'),timing=('stable_timing','sum'),ownership=('ownership','sum'),prof=('verified_prof','sum'),clean=('clean','sum'),flat=('age_flat','sum'),pause=('pause','sum'),original=('original','sum'),years=('years','sum')).to_string())
