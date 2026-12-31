"""Run from MASSMECH root. Compare changes in covered and uncovered school levels."""
from pathlib import Path
import pandas as pd,numpy as np
from scipy.stats import t
from statsmodels.stats.multitest import multipletests
out=Path(__file__).resolve().parent
p=pd.read_csv('did-dec31/policy.csv').set_index(['code','year']).sort_index()
w=pd.read_csv('council-dec30/guarantees/windows.csv').query("level=='1T3' and common=='ok'").rename(columns={'t':'year'}).set_index(['code','year'])
assert p.index.is_unique and p.index.isin(w.index).all()
u=pd.read_csv('trajectories/data/panel.csv.gz').set_index(['code','year','stage']).sort_index().unstack('stage')
s=pd.read_csv('trajectories/data/school_structure.csv.gz').set_index(['code','year','stage']).sort_index().unstack('stage')
assert u.index.is_unique and s.index.is_unique
def at(v,j):
    i=p.index
    ix=pd.MultiIndex.from_arrays([i.get_level_values(0),i.get_level_values(1)+j])
    return v.reindex(ix).set_axis(i)
p=p[p.policy.isin(['stable','comp_only','joint'])].copy()
p['event']=p.COMP_delta>0
p['first']=p.event.groupby(level=0).cumsum()==1
p['income']=at(u.income.primary,-1)
p['stable']=True
p['flags']=False
p['start_stage']=''
for level in ['primary','lower','upper']:
    begin=at(s.entry[level],-1)-at(s.entry.primary,-1)
    ending=begin+at(s.duration[level],-1)
    p[level+'_start']=begin
    p[level+'_end']=ending
    p[level+'_added']=(p.COMP.clip(begin,ending)-p.COMP_old.clip(begin,ending))
    p.loc[(p.COMP_old>=begin)&(p.COMP_old<ending),'start_stage']=level
    for k in ['entry','duration']:
        v=s[k][level]
        for j in range(-4,3):
            p['stable'] &= at(v,j).eq(at(v,-1))
    for k in ['age_flag','roll_flag']:
        for j in range(-4,3):p['flags'] |= at(u[k][level],j).notna()
p['valid']=(p.lower_start==p.primary_end)&(p.upper_start==p.lower_end)&(p.COMP<=p.upper_end)&(p.COMP_old>0)
p['reach']=np.select([p.primary_added.gt(0),p.lower_added.gt(0)&p.upper_added.gt(0),p.lower_added.gt(0),p.upper_added.gt(0)],['primary','both','lower','upper'],default='stable')
for stage in ['primary','lower','upper']:
    start=at(s.entry[stage],0)-at(s.entry.primary,0)
    end=start+at(s.duration[stage],0)
    p['at_change_'+stage]=(p.COMP.clip(start,end)-p.COMP_old.clip(start,end))
p[p.event].reset_index().to_csv(out/'extensions.csv',index=False)
print(p[p.event].groupby(['reach','stable','valid']).size())
rows=[]
cases=[]
def contrast(name,coverage,a,b,choice,mode):
    z=p.copy()
    if mode!='original':z=z[z.stable&z.valid]
    if mode=='unflagged':z=z[~z['flags']]
    if mode=='first':z=z[~z.event|z['first']]
    if mode=='isolated':z=z[z.policy!='joint']
    if mode!='original':z=z[(z.start_stage==choice)&((z.reach==coverage)|(~z.event))]
    for l in (['primary','lower','upper'] if mode=='common' else [a,b]):
        for k in ['pupils','age','gross']:
            rolls=u.roll[l].where(u.roll[l]>0)
            ages=u.age[l].where(u.age[l]>0)
            v={'pupils':100*np.log(rolls),'age':100*np.log(ages),'gross':100*rolls/ages}[k]
            z[l+'_'+k+'_pre']=at(v,-1)-at(v,-4)
            z[l+'_'+k+'_post']=at(v,2)-at(v,-1)
            z[l+'_'+k+'_earlier']=at(v,-4)-at(v,-7)
    z=z.dropna(subset=['income']+[k for k in z.columns if k.endswith(('_pre','_post'))]).reset_index()
    if mode=='precheck':z=z.dropna(subset=[k for k in z.columns if k.endswith('_earlier')])
    keys=['year']+(['COMP_old'] if mode=='exact' else [])
    z=z[z.groupby(keys).event.transform('nunique')==2].copy()
    e=z[z.event].copy()
    c=z[~z.event].copy()
    n=e.code.nunique()
    m=c.code.nunique()
    if min(n,m)==0:return
    e['weight']=1/n/e.groupby('code').code.transform('size')
    c['weight']=c.set_index(keys).index.map(e.groupby(keys).weight.sum())/c.groupby(keys).code.transform('size')
    assert np.isclose(c.weight.sum(),1)
    cases.append(pd.concat([e,c]).assign(name=name,mode=mode))
    for k in ['pupils','age','gross']:
        for f in [e,c]:
            for phase in ['pre','post','earlier']:
                f[phase]=f[a+'_'+k+'_'+phase]-f[b+'_'+k+'_'+phase]
            f['did']=f.post-f.pre
        for phase in ['pre','post','did']+(['earlier'] if mode=='precheck' else []):
            estimate=e[phase]@e.weight-c[phase]@c.weight
            row=dict(name=name,mode=mode,target=a,other=b,metric=k,phase=phase,n=n,controls=m,events=len(e),comparison_windows=len(c),estimate=estimate,treated_change=e[phase]@e.weight,control_change=c[phase]@c.weight)
            if phase!='did':
                for l in [a,b]:
                    v=l+'_'+k+'_'+phase
                    row[l+'_gap']=e[v]@e.weight-c[v]@c.weight
            if min(n,m)>=8:
                avg=c.groupby(keys)[phase].mean()
                e0=e.weight*(e[phase]-e.set_index(keys).index.map(avg)-estimate)
                c0=-c.weight*(c[phase]-c.set_index(keys).index.map(avg))
                score=pd.concat([e0,c0]).groupby(pd.concat([e.code,c.code])).sum()
                se=np.sqrt((score**2).sum()*len(score)/(len(score)-1))
                df=min(n,m)-1
                width=t.ppf(.975,df)*se
                row.update(lo=estimate-width,hi=estimate+width,p=2*t.sf(abs(estimate/se),df))
            rows.append(row)
for a in ['lower','upper']:contrast('pooled '+a,'all',a,'primary',a,'original')
for name,cov,a,b in [('lower only','lower','lower','primary'),('lower vs upper','lower','lower','upper'),('upper only','upper','upper','primary'),('upper vs lower','upper','upper','lower'),('uncovered lower','upper','lower','primary')]:
    for mode in ['main','exact','unflagged','first','isolated','precheck','common']:
        contrast(name,cov,a,b,cov,mode)
r=pd.DataFrame(rows)
assert abs(r.query("name=='pooled lower' and metric=='gross' and phase=='post'").estimate.iloc[0]-3.607434718)<1e-6
use=r.p.notna()&~r['mode'].eq('original')
r.loc[use,'holm']=multipletests(r.loc[use,'p'],method='holm')[1]
r.to_csv(out/'estimates.csv',index=False)
pd.concat(cases).to_csv(out/'cases.csv',index=False)
print(r.query("metric=='gross' and phase=='post' and mode in ['original','main','exact']")[['name','mode','n','controls','estimate','lo','hi']].round(2).to_string(index=False))
