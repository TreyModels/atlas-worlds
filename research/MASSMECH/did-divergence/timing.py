from diverge import *
base=cohort(1998,2018,40)
base['africa']=d.xs(1998,level='year').region.str.contains('Africa').astype(float)
base['pop']=base.pop_log
base['stage']=base.school
base['fast']=base.group.eq('fast')
base['slow']=base.group.eq('slow')
series=['school','primary_completion','lower_completion','upper_completion','income','electricity','dpt','fertility','wage','paid','admin_rate','admin_share','wage_log','admin_log','job_log','pop_log','jobs_rate','farm_share','urban_share','education_rate']
a=base[['group','africa','fast','slow']].copy()
for yr in [1998,2003,2008,2013,2018]:
 for k in series:a[k+str(yr)]=d.xs(yr,level='year')[k]
a.to_csv(out/'trajectories.csv')
r=[]
for k in series[4:]:
 for mid in [2003,2008,2013]:
    x=a.copy()
    x['early']=x[k+str(mid)]-x[k+'1998']
    x['later']=x[k+'2018']-x[k+str(mid)]
    x['school_early']=x['school'+str(mid)]-x.school1998
    x['school_late']=x.school2018-x['school'+str(mid)]
    if k=='income':x[['early','later']]*=100
    for direction in ['jobs first','school first']:
        if direction=='school first':x['X']=x.school_early/10;x['Y']=x.later
        else:
            x['X']=x.early/(1 if k in ['admin_share','fertility'] else 10)
            x['Y']=x.school_late
        for mode in ['base','prior','region']:
            ctl=list(dict.fromkeys(['school1998','income1998',k+'1998']))
            if mode in ['prior','region']:ctl+=['school_early' if direction=='jobs first' else 'early']
            if mode=='region':ctl+=['africa']
            f=fit(x,'Y','X',ctl)
            if f:r.append(dict(outcome=k,breakyear=mid,direction=direction,mode=mode,**f))
v=pd.DataFrame(r)
v['holm']=np.nan
for _,g in v.groupby(['breakyear','direction','mode']):
 ix=g.p.sort_values().index
 v.loc[ix,'holm']=np.minimum(1,np.maximum.accumulate(v.loc[ix,'p'].values*np.arange(len(ix),0,-1)))
v.to_csv(out/'timing.csv',index=False)
print(v.query("breakyear==2008 and direction=='jobs first' and mode=='prior'")[['outcome','n','estimate','lo','hi','holm']].round(2).to_string(index=False))
print(v.query("breakyear==2008 and direction=='school first' and mode=='prior' and outcome in ['electricity','wage','paid','admin_rate','income','dpt']").round(2).to_string(index=False))
print(a.groupby('group',observed=True)[['school1998','school2008','school2018','wage1998','wage2008','wage2018','admin_rate1998','admin_rate2008','admin_rate2018']].mean().round(1).T)
