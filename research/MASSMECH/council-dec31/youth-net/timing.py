from audit import *
p=primary.copy()
p['future_followup']=p.youth_u7-p.youth_u4
p['next_year']=p.youth_u4-p.youth_u3
p['later_two']=p.youth_u6-p.youth_u4
p['fourth_year']=p.youth_u7-p.youth_u6
p['concurrent']=p.youth_u3-p.youth_u
p['lagged']=p.youth_u-p['youth_u-3']
p['lagged_one']=p.youth_u-p['youth_u-1']
p['future_one']=p.youth_u5-p.youth_u4
p['future_two']=p.youth_u6-p.youth_u5
p['after_2']=(p.youth_u8-p.youth_u5)
p['after_3']=(p.youth_u9-p.youth_u6)
p['u_later']=p.later/5
p['u_gap']=p.gap/5
p['future_u_net']=p.net_gain
p['pre_change']=p.net-p['net-3']
p['later_net']=p.net6-p.net3
p['separated_net']=p.net7-p.net4
p['pre_gdp']=p.gdp_log-p['gdp_log-3']
p['age3_diff']=p.age_pop6-p.age_pop3
p['prior_age']=p.age_pop-p['age_pop-3']
p['lagged_count']=p.level_count-p['level_count-3']
p['ratio_count']=p.any_count3-p.any_count
p['age_shift']=p.age_pop3-p.age_pop
p['retained']=p.groupby('code').net_up.transform('sum').ge(2)&p.groupby('code').net_up.transform('size').sub(p.groupby('code').net_up.transform('sum')).ge(2)
gap=filter_data(p,['gap','youth_u4','youth_u7'])
print('gap dates',gap.groupby('year').size().to_dict())
for name,a in [('all',gap),('same_calendar',gap[gap.same]),('all_calendar',gap[gap.all_years]),
               ('strict',gap[gap.clean_pair]),('rise',gap[gap.net_change>0]),('fall',gap[gap.net_change<0]),
               ('net_count_gain',gap[gap.net_gain.gt(0)&gap.age_gain.gt(0)]),
               ('gross_net_gain',gap[gap.net_gain.gt(0)&gap.gross_gain.gt(0)]),
               ('all_gain',gap[gap.net_gain.gt(0)&gap.gross_gain.gt(0)&gap.level_gain.gt(0)&gap.age_gain.gt(0)]),
               ('LMIC',gap[gap.income_group.ne('High income countries')]),
               ('high',gap[gap.income_group.eq('High income countries')]),('no_covid',gap[gap.year<=2012]),
               ('clean_full',gap[gap.continuous]),('all_dates',gap[gap.year<=2016])]:
    for tag,co in [('anchor',control),('initial',start_control),('gap_start',['net','youth_u4',*control[2:]])]:
        for target in ['later','gap']:
            fit(name+'_'+tag+'_'+target,a,response=target,controls=co)
            fit(name+'_'+tag+'_reverse_'+target,a,response='net_change',predictor='u_'+target,controls=co)
    for target in ['next_year','later_two','fourth_year','concurrent']:
        fit(name+'_step_'+target,a,response=target)
    fit(name+'_net_on_gap_count',a,response='gap',predictor='age_gain',controls=['any_count',*control[1:]])
    fit(name+'_net_on_gap_gross',a,response='gap',predictor='gross_gain',controls=['gross',*control[1:]])
    fit(name+'_net_on_gap_level',a,response='gap',predictor='level_gain',controls=['level_count',*control[1:]])
    if name in ['rise','fall','net_count_gain','gross_net_gain','all_gain']:continue
    fit(name+'_gap_piecewise_rise',a,response='gap',controls=[*control,'net_rise'])
    fit(name+'_gap_piecewise_delta',a,response='gap',predictor='net_rise',controls=[*control,'net_gain'])
for tag,co in [('anchor',control),('initial',start_control),('lagged',['net','youth_u-3',*control[2:]])]:
    common=filter_data(p,['gap','lagged','current','later','after_2','after_3'])
    for target in ['lagged','current','later','gap','after_2','after_3']:
        fit('common_'+tag+'_'+target,common,response=target,controls=co)
    same=common[common.same]
    for target in ['lagged','current','later','gap','after_2','after_3']:
        fit('common_calendar_'+tag+'_'+target,same,response=target,controls=co)
    for i in range(-3,9):
        common['annual_delta']=common['youth_u'+str(i+1) if i!=-1 else 'youth_u']-common['youth_u'+str(i) if i!=0 else 'youth_u']
        fit('common_'+tag+'_year_'+str(i),common,response='annual_delta',controls=co)
for t in [0,1,2]:
    a=gap[gap.year%3==t]
    fit('nonoverlap_'+str(t)+'_main',a)
    fit('nonoverlap_'+str(t)+'_gap',a,response='gap')
for label,a in [('main',p),('same',p[p.same]),('forecast',p[p.year<=2013]),('observed',p[p.reported_u.notna()])]:
    fit(label+'_no_end_control',a,controls=['net','gdp_log','growth','age_diff'])
    fit(label+'_prior_control',a,controls=[*control,'prior'])
    fit(label+'_prior_initial_control',a,controls=[*start_control,'prior'])
    fit(label+'_future_control',a,controls=[*control,'age3_diff'])
    fit(label+'_prior_net_trend',a,controls=[*control,'pre_change'])
    fit(label+'_prior_joint',a,controls=[*control,'pre_change','prior','pre_gdp','prior_age'])
save('timing.csv')
