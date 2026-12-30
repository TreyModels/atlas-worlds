"""ISCO skill tiers by education; partial identification for ages 25–54.
Use matched source and year, same three-year change estimator as earlier.
"""
from pathlib import Path
import numpy as np
import pandas as pd
from local_fit import fit
cache=Path.home()/'overnight-research-local/massmech-ilo'
a=pd.read_csv('age_panel.csv')
keys=['iso','source','year']
def load(kind):
    path=cache/f'EMP_TEMP_SEX_{kind}_NB_A.csv.gz'
    d=pd.read_csv(path,low_memory=False).rename(columns={'time':'year','ref_area':'iso'})
    d=d[(d.sex=='SEX_T')&d.iso.isin(a.iso)&~d.obs_status.isin(['B','M','I','P','U'])].copy()
    d['skill']=d.classif1 if kind=='OCU_EDU' else d.classif2
    d['group']=d.classif2 if kind=='OCU_EDU' else d.classif1
    d=d[d.skill.isin(['OCU_SKILL_TOTAL','OCU_SKILL_L1','OCU_SKILL_L2','OCU_SKILL_L34','OCU_SKILL_X'])].copy()
    d['skill']=d.skill.str.replace('OCU_SKILL_','',regex=False)
    d['notes']=d[['note_source','note_indicator','note_classif']].fillna('').agg('|'.join,axis=1)
    z=d.pivot(index=keys+['group'],columns='skill',values='obs_value')
    z['notes']=d[d.skill=='TOTAL'].set_index(keys+['group']).notes
    return z.reset_index()
edu=load('OCU_EDU')
age=load('AGE_OCU')
def sub(d,group,prefix):
    return d[d.group==group].drop(columns='group').rename(columns={x:prefix+x for x in ['L1','L2','L34','TOTAL','X','notes']})
allages=a.query("age=='YGE15'")
prime=a.query("age=='Y25-54'")
frames=[]
for k in [1,2,3]:
    z=allages[keys+[f'spread{k}',f'pop_{k}',f'emp_{k}',f'popnote_{k}']].merge(sub(edu,f'EDU_ISCED11_{k}','old'),on=keys)
    z=z.merge(sub(edu,'EDU_ISCED11_TOTAL','national'),on=keys)
    z=z.merge(prime[keys+[f'spread{k}',f'pop_{k}',f'emp_{k}']].rename(columns={f'spread{k}':'prime_spread',f'pop_{k}':'prime_pop',f'emp_{k}':'prime_emp'}),on=keys,how='left')
    z=z.merge(sub(age,'AGE_AGGREGATE_Y25-54','prime'),on=keys,how='left')
    z=z.rename(columns={f'spread{k}':'spread',f'pop_{k}':'pop',f'emp_{k}':'emp',f'popnote_{k}':'popnote'})
    z=z[(z.oldTOTAL>0)&(z['pop']>0)&np.isclose(z.oldTOTAL,z.emp,rtol=.001,atol=.005)&z.spread.notna()].copy()
    z['level']=k
    z['prime_ok']=np.isclose(z.primeTOTAL,prime.set_index(keys).reindex(pd.MultiIndex.from_frame(z[keys])).emp_TOTAL,rtol=.001,atol=.005)&(z.prime_emp>0)&(z.prime_emp<=z.oldTOTAL+.005)&(z.primeTOTAL<=z.nationalTOTAL+.005)
    for tier in ['L1','L34']:
        z[tier]=100*z['old'+tier]/z.oldTOTAL
        z[tier+'_pop']=100*z['old'+tier]/z['pop']
        z[tier+'_rel']=z[tier]-100*z['national'+tier]/z.nationalTOTAL
        # Prime-age counts bounded by the two margins and their complements.
        A=z.prime_emp
        E=z.oldTOTAL
        T=z.nationalTOTAL
        P=z.primeTOTAL
        F=z['old'+tier]
        H=z['prime'+tier]
        N=z['national'+tier]
        lo=np.maximum.reduce([np.zeros(len(z)),F-(E-A),H-(P-A),F+H-N])
        hi=np.minimum.reduce([A,F,H,T-E-P+A-N+F+H])
        valid=z.prime_ok&(lo<=hi+.005)&z.prime_spread.notna()
        z[tier+'_lo']=np.where(valid,100*np.maximum(lo,0)/A,np.nan)
        z[tier+'_hi']=np.where(valid,100*np.minimum(hi,A)/A,np.nan)
    frames.append(z)
panel=pd.concat(frames)
panel.to_csv('occupation_panel.csv',index=False)
results=[]
bounds=[]
windows=[]
for k,g in panel.groupby('level'):
 for h in [3,5]:
    s=g.merge(g.assign(year=g.year-h),on=keys,suffixes=('','_e'))
    s=s[(s.oldnotes==s.oldnotes_e)&(s.popnote==s.popnote_e)&(s.nationalnotes==s.nationalnotes_e)]
    for tier in ['L1','L34']:
        for metric in [tier,tier+'_pop',tier+'_rel']:
            x=s.dropna(subset=[metric,metric+'_e']).copy()
            x['dx']=x.spread_e-x.spread
            x['x0']=x.spread
            x['y0']=x[metric]
            x['dy']=x[metric+'_e']-x.y0
            x['metric']=metric
            x['horizon']=h
            windows.append(x[keys+['level','metric','horizon','dx','dy','x0','y0']])
            for label,v in [('all',x),('rising',x[x.dx>0]),('stable',x[x.dx.abs()<=10]),('rising_stable',x[x.dx.between(0,10,inclusive='right')])]:
                r=fit(v,'adjusted')
                if r:results.append(dict(level=k,horizon=h,metric=metric,sample=label,**r))
        x=s.dropna(subset=[tier+'_lo',tier+'_hi',tier+'_lo_e',tier+'_hi_e']).copy()
        x=x[x.primenotes==x.primenotes_e]
        x['dx']=x.prime_spread_e-x.prime_spread
        x['low_change']=x[tier+'_lo_e']-x[tier+'_hi']
        x['high_change']=x[tier+'_hi_e']-x[tier+'_lo']
        for name,v in [('all',x),('rising',x[x.dx>0])]:
            if not len(v):continue
            bounds.append(dict(level=k,tier=tier,horizon=h,sample=name,n=len(v),countries=v.iso.nunique(),certain_up=(v.low_change>.01).sum(),certain_down=(v.high_change<-.01).sum(),lower=v.groupby('iso').low_change.mean().mean(),upper=v.groupby('iso').high_change.mean().mean()))
f=pd.DataFrame(results)
f.to_csv('occupation_results.csv',index=False)
pd.concat(windows).to_csv('occupation_windows.csv',index=False)
b=pd.DataFrame(bounds)
b.to_csv('prime_bounds.csv',index=False)
print(f.query("horizon==3 and sample=='all'").round(2).to_string(index=False))
print(f.query("horizon==3 and sample=='rising_stable' and metric in ['L1','L34']").round(2).to_string(index=False))
print(b.query("horizon==3").round(2).to_string(index=False))
