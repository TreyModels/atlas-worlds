from did import *
# A pause comes after a rise. Compare subsequent gains against systems with
# another rise and the same prior history, using annual records through t+3.
for stage,d in s.groupby('stage'):
    d=d.sort_values(['code','year']).copy()
    y=d.groupby('code')
    prior=y.enrolment.shift(3)-y.enrolment.shift(6)
    interval=d.enrolment-y.enrolment.shift(3)
    later=y.enrolment.shift(-3)-d.enrolment
    valid=(prior>3)&(interval>=-3)&(d.year<=2019)&later.notna()&d.underlying
    a=d[['code','year','region']].rename(columns={'year':'t'})
    a['log_income']=y.log_income.shift(3)
    a['treated']=interval<=3
    a['baseline']=y.enrolment.shift(3)
    for name in ['enrolment','log_roll','log_staff','log_age','log_density','log_rate']:
        a['before']=y[name].shift(3)-y[name].shift(6)
        a['after']=y[name].shift(-3)-d[name]
        g=a[valid].copy()
        run(g,'pause_after_rise',stage,name,'prior_rise',variants=('calendar','matched'))
    a['before']=prior
    a['after']=100*(later>3)
    run(a[valid],'pause_after_rise',stage,'restart','prior_rise',variants=('calendar','matched'))
    for name in ['log_roll','log_staff']:
        a['before']=100*(y[name].shift(3)>y[name].shift(6))
        a['after']=100*(y[name].shift(-3)>d[name])
        g=a[valid&y[name].shift(-3).notna()&d[name].notna()&y[name].shift(6).notna()&y[name].shift(3).notna()]
        run(g,'pause_after_rise',stage,name+'_continues','prior_rise',variants=('calendar','matched'))
pd.DataFrame(results).to_csv('persistence.csv',index=False)
