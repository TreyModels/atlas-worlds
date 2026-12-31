from run268 import *
def dynamics():
    h=pd.read_csv('feedback_cohorts.csv')
    f=h.sort_values(['code','year'])
    g=f.groupby('code')
    for i,s0,nxt in [(2,'primary','secondary'),(3,'secondary','lower'),(5,'primary','secondary')]:
        z=f[['code','year','region']].copy()
        x=f[s0]-g[s0].shift(1)
        first=(x>3)&(g[s0].shift(-1)>f[s0])
        earlier=first.groupby(f.code).cummax().groupby(f.code).shift(1,fill_value=False)
        z['arm']=flag(first&~earlier,(x<=0)&~earlier)
        if i==5:
            prior=f.secondary-g.secondary.shift(1)
            z['arm']=flag(first&~earlier&(prior>0),first&~earlier&(prior<=0))
        for y in [nxt,'upper','post']:
            z['pre']=g[y].shift(1)-g[y].shift(2)
            z['mid']=f[y]-g[y].shift(1)
            z['post']=g[y].shift(-1)-f[y]
            test(i,'Cohort '+s0+' sustained gains → '+y,z,'births' if y=='post' else 'pp',note='Female attainment, not entry. Lower and upper refer to the next generation.')
    d=pd.read_csv(Path.home()/'overnight-research-local/education-onset/history/mortality.csv')
    d=d.rename(columns={'Code':'code','Year':'year','Child mortality rate':'mortality'})
    f=f.merge(d[['code','year','mortality']],on=['code','year'],how='left')
    g=f.groupby('code')
    z=f[['code','year','region']].copy()
    change=f.mortality-g.mortality.shift(1)
    z['arm']=flag(change< -1,change.between(-.25,.25))
    z['base']=g.post.shift(1)
    z['lag']=z.base-g.post.shift(2)
    z['income']=f.base_income
    for y in ['early','post','lower','upper']:
        z['pre']=g[y].shift(1)
        z['post']=f[y]
        for method in ['year','matched']:
            test(41,'Under-five mortality decline → '+y,z,'births' if y in ['early','post'] else 'pp',method=method,kind='levels',note='Under-five mortality proxy, not infant mortality')
def labour():
    lab=pd.read_csv(R/'progression-dec30/labour/labour_panel.csv')
    for j,s0 in enumerate(stages[:3],1):
        d=lab[['iso','source','year','spread'+str(j),'real_'+str(j),'realhour_'+str(j),'paid_'+str(j)]].copy()
        d.columns=['code','source','year','higher','monthly','hourly','paid']
        d['expected']=d.monthly+np.log(d.paid.where(d.paid>0)/100)
        for span in [3,5]:
            z=d.merge(d,on=['code','source'],suffixes=['','_after'])
            z=z[z.year_after==z.year+span].copy()
            z['arm']=arm((z.higher_after-z.higher).to_numpy())
            for k in ['monthly','hourly','expected','paid']:
                z['pre']=z[k]*(1 if k=='paid' else 100)
                z['post']=z[k+'_after']*(1 if k=='paid' else 100)
                test(132 if k=='expected' else 130 if k=='paid' else 131,s0+' higher attainment share → '+k+' '+str(span)+'y',z,'pp' if k=='paid' else 'log',kind='during',note='Same ILO source, higher adult attainment share rather than schooling flow')
def staffing():
    rows=[]
    for st in stages:
        k=st+'_teachers'
        arm0=arm(col(k),100*np.log(1.05))
        z=base_frame(arm0)
        keys=[st+'_'+m for m in ['pupils','teachers','pupils_per_teacher','age']]
        for name in keys:
            for typ,array in [('prior',before),('during',delta),('later',after)]:
                z[name+'_'+typ]=col(name,array)
        z=z.dropna()
        for group in ['all','LMIC']:
            for name in keys:
                z['pre']=z[name+'_prior']
                z['mid']=z[name+'_during']
                z['post']=z[name+'_later']
                test(60,st+' common sample → '+name,z,'log',group)
                a0=results[-1]
                if a0['contrast']==st+' common sample → '+name:
                    rows.append(a0.copy())
            r=pd.DataFrame(rows).query('sample==@group').tail(4)
            for key in ['pre_gap','mid_gap','post_gap']:
                assert np.isclose(r.iloc[0][key]-r.iloc[1][key],r.iloc[2][key])
    pd.DataFrame(rows).to_csv(out/'staffing.csv',index=False)
def timing():
    # Rules for an actual change in school cycles, distinct from changes in compulsory years.
    struct=pd.read_csv('structure.csv')
    for st in stages[:3]:
        h=struct[struct.stage==st].set_index(['code','year']).reindex(pd.MultiIndex.from_frame(p[['country','year']]))
        age=h.entry.to_numpy()
        length=h.duration.to_numpy()
        for key,values in [('entry',age),('length',length)]:
            d=shift(values,3)-values
            z=base_frame(flag(abs(d)>0,d==0))
            for y in [st+'_pupils',st+'_gross',st+'_age']:
                z['pre']=lvl(y)
                z['post']=col(y,b)
                test(31,st+' '+key+' changes → '+y,z,u[y],kind='during',note='Unmasked endpoints intentionally retain changes in school definitions')
    d=pd.read_csv(C/'law/results/comparisons.csv').query("check=='primary'").iloc[0]
    assert np.isclose(d.contrast_pp,d.D_mid-(d.D_low+d.D_high)/2)
    q=pd.read_csv(D/'funding_reversals.csv')
    q.groupby('pair').agg(countries=('code','nunique'),mean_household=('household_gap','mean'),mean_public=('public_gap','mean'),positive=('household_gap',lambda x:(x>0).sum())).to_csv(out/'reversals.csv')
    f=pd.read_csv(R/'progression-dec30/cohorts/cohort_grades.csv')
    f['reproduced']=f.later_intake*f.earlier_roll/f.earlier_intake-f.earlier_roll
    assert np.allclose(f.reproduced,f.expected,atol=1)
    f[['country','variant','grade','observed','expected','difference','reproduced']].to_csv(out/'grade_accounting.csv',index=False)
def panel_cases():
    # Full dates across the prior, exposure and follow-up intervals.
    for i,x,y in [(60,'primary_teachers','primary_pupils'),(60,'lower_teachers','lower_pupils'),(60,'upper_teachers','upper_pupils'),(60,'tertiary_teachers','tertiary_pupils'),(46,'lower_completion','upper_pupils'),(39,'fertility','upper_completion'),(71,'secondary_budget','upper_teachers')]:
        z=base_frame(arm(col(x),100*np.log(1.05) if i in [60,71] else 3 if i==46 else 0,-1 if i==39 else 1))
        z['pre']=col(y,before)
        z['mid']=col(y)
        z['post']=col(y,after)
        z['base']=lvl(y)
        z['lag']=col(y,before)
        z=z.dropna()
        for method in ['year','region','matched']:
            test(i,x+' → '+y+' restricted',z,u[y],method=method)
        test(i,x+' → '+y+' first eligible',z.sort_values('year').drop_duplicates('code'),u[y],kind='first eligible')
        for offset in range(3):
            test(i,x+' → '+y+' calendar '+str(offset),z[z.year%3==offset],u[y],kind='nonoverlapping')
        for horizon in [1,5,10]:
            h=z.copy()
            h['post']=(shift(lvl(y),3+horizon)-shift(lvl(y),3))[h.index]*3/horizon
            test(i,x+' → '+y+' '+str(horizon)+'y',h,u[y],kind='horizon')
        q=z.copy()
        q['pre']=(shift(lvl(y),-3)-shift(lvl(y),-6))[q.index]
        q['post']=q.lag
        test(i,x+' → '+y+' pre-period placebo',q,u[y],kind='placebo')
        for split,sel in [('early',z.year<=2009),('late',z.year>2009)]:
            test(i,x+' → '+y+' '+split,z[sel],u[y],kind='period split')
        for k in sorted(z.region.unique()):
            test(i,x+' → '+y+' omit '+k,z[z.region!=k],u[y],kind='leave region out')
dynamics()
labour()
staffing()
timing()
panel_cases()
pd.DataFrame(results).to_csv(out/'further.csv',index=False)
pd.DataFrame(audit).to_csv(out/'further_support.csv',index=False)
pd.concat(details).to_csv(out/'further_cases.csv.gz',index=False)
print(len(results),len(audit))
