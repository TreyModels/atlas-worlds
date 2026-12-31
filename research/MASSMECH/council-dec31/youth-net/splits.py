from audit import *
p=primary.copy()
p['gross_count_gain']=(p.roll3-p.roll)/p.age*20
p['log_net_gain']=100*np.log(p.net3/p.net)/5
p['net_share_effect']=(p.net3-p.net)*(p.age3+p.age)/(2*p.age*5)
p['age_component']=(p.age3-p.age)*(p.net3+p.net)/(2*p.age*5)
p['net_cut']=p.net_gain.clip(upper=0)
p['net_gain_abs']=p.net_gain.abs()
p['net_shrink']=p.net_gain.lt(0)
p['both_sides']=p.groupby('code').net_up.transform('sum').ge(2)&p.groupby('code').net_shrink.transform('sum').ge(2)
p['count_change']=p.participant_count3-p.participant_count
p['gross_count_change']=p.roll3-p.roll
p['gross_count_plus']=p.gross_count_change.gt(0).astype(float)
p['net_count_plus']=p.count_change.gt(0).astype(float)
p['net_pos_count']=p.net_gain*p.net_count_plus
p['net_pos_gross']=p.net_gain*p.gross_count_plus
p['gross_age_gain']=p.gross_gain*p.net_count_plus
p['age_shrink']=p.age_diff.lt(0).astype(float)
p['age_shrink_response']=p.age_shrink*p.net_gain
p['net_rate_diff']=p.net_change-p.gross_change
p['net_positive']=p.net_gain.gt(0)
p['net_change_sq']=p.net_gain**2
p['initial_squared']=p.net**2
p['gap_exposed']=p.gap
p['effective_gdp']=p.gdp_log6-p.gdp_log3
p['age_count_level']=p.age_pop+p.net
p['count_growth_per_initial_age']=p.net_count_gain
p['net_plus_gross']=p.net_gain+p.gross_gain
p['net_difference']=p.net_gain-p.gross_gain
p['later_demographics']=p.age_pop6-p.age_pop3
p['reported_young']=p.reported_u6-p.reported_u3
p['official_rate_change']=p.net_gain-p.net_derived
assert np.nanmax(abs(p.official_rate_change))<.004
assert np.nanmax(abs(p.held_age_gain-p.age_component-p.net_share_effect))<1e-7
for name,a in [('full',p),('rise',p[p.net_positive]),('fall',p[p.net_shrink]),('no_gain',p[~p.net_positive]),
               ('gain_count',p[p.count_change.gt(0)]),('fall_count',p[p.count_change.lt(0)]),
               ('gain_gross',p[p.gross_gain.gt(0)]),('fall_gross',p[p.gross_gain.lt(0)]),
               ('gain_level',p[p.gross_count_change.gt(0)]),('fall_level',p[p.gross_count_change.lt(0)]),
               ('gain_both_counts',p[p.count_change.gt(0)&p.gross_count_change.gt(0)]),
               ('fall_both_counts',p[p.count_change.lt(0)&p.gross_count_change.lt(0)]),
               ('gain_both_rates',p[p.net_positive&p.gross_gain.gt(0)]),('fall_both_rates',p[p.net_shrink&p.gross_gain.lt(0)]),
               ('triple_gain',p[p.net_positive&p.gross_gain.gt(0)&p.count_change.gt(0)]),
               ('all_gain',p[p.net_positive&p.gross_gain.gt(0)&p.count_change.gt(0)&p.gross_count_change.gt(0)]),
               ('positive_ratio_count',p[p.net_positive&p.count_change.gt(0)]),
               ('ratio_up_count_down',p[p.net_positive&p.count_change.lt(0)]),
               ('ratio_down_count_up',p[p.net_shrink&p.count_change.gt(0)]),
               ('gain_net_gross_down',p[p.net_positive&p.gross_gain.lt(0)]),
               ('gain_net_gross_up',p[p.net_positive&p.gross_gain.gt(0)]),
               ('constant_school_population',p[p.age_diff.abs()<3]),('age_grows',p[p.age_diff>=0]),('age_falls',p[p.age_diff<0]),
               ('nonoverlap',p[p.year%3==0]),('no_covid',p[p.year<=2013]),('no_covid_school_only',p[p.year<=2016]),
               ('same_calendar',p[p.same]),('continuous',p[p.continuous]),('strict',p[p.clean_pair]),
               ('before2020',p[p.year+6<2020]),('LMIC',p[p.income_group.ne('High income countries')]),
               ('high',p[p.income_group.eq('High income countries')]),
               ('same_stable_age',p[p.same&p.all_years]),('all_codes_rise',p[p.net_positive&p.both_sides]),
               ('all_codes_fall',p[p.net_shrink&p.both_sides])]:
    fit(name+'_original',a,'net_change','after')
    fit(name+'_prospective',a)
    fit(name+'_start',a,controls=start_control)
    fit(name+'_adult',a,response='after_adult')
    fit(name+'_age_gap',a,response='excess')
    fit(name+'_age_count',a,predictor='age_gain',controls=['any_count',*control[1:]])
    fit(name+'_gross',a,predictor='gross_gain',controls=['gross',*control[1:]])
    fit(name+'_roll',a,predictor='level_gain',controls=['level_count',*control[1:]])
    if name in ['full','rise','fall','same_calendar','strict','gain_both_rates','all_gain','positive_ratio_count','LMIC']:
        fit(name+'_population_unemployed',a,response='after_unemp_pop')
        fit(name+'_employment',a,response='after_emp')
        fit(name+'_participation',a,response='after_lfp')
        fit(name+'_observed_derived',a,predictor='net_derived')
        fit(name+'_wage',a,controls=[*control,'effective_gdp'])
        fit(name+'_region_year',a,mode='year_region')
for name,a in [('full',p),('both',p[p.both_sides]),('same',p[p.same]),('LMIC',p[p.income_group.ne('High income countries')]),('clean',p[p.clean_pair])]:
    for label,c in [('anchor',control),('start',start_control)]:
        fit(name+'_'+label+'_kink',a,'later','net_rise',[*c,'net_gain'])
        fit(name+'_'+label+'_decline_slope',a,'later','net_gain',[*c,'net_rise'])
        fit(name+'_'+label+'_rise_slope',a,'later','net_gain',[*c,'net_cut'])
        fit(name+'_'+label+'_interaction',a,'later','net_interaction',[*c,'net_gain','net_up'])
        fit(name+'_'+label+'_net_and_gross',a,'later','net_gain',[*c,'gross_gain','gross'])
        fit(name+'_'+label+'_gross_and_net',a,'later','gross_gain',[*c,'net_gain','gross'])
        fit(name+'_'+label+'_net_and_roll',a,'later','net_gain',[*c,'level_gain','level_count'])
        fit(name+'_'+label+'_roll_and_net',a,'later','level_gain',[*c,'net_gain','level_count'])
        fit(name+'_'+label+'_count_plus_gross',a,'later','age_gain',['any_count',*c[1:],'gross_gain','gross'])
        fit(name+'_'+label+'_count_plus_level',a,'later','age_gain',['any_count',*c[1:],'level_gain','level_count'])
        fit(name+'_'+label+'_count_population',a,'later','net_count_gain',[*c,'age_component'])
        fit(name+'_'+label+'_population_component',a,'later','age_component',[*c,'net_share_effect'])
        fit(name+'_'+label+'_cohort_interaction',a,'later','age_shrink_response',[*c,'net_gain','age_shrink'])
        fit(name+'_'+label+'_count_interaction',a,'later','net_pos_count',[*c,'net_gain','net_count_plus'])
        fit(name+'_'+label+'_gross_interaction',a,'later','net_pos_gross',[*c,'net_gain','gross_count_plus'])
        fit(name+'_'+label+'_excess_control',a,'later','net_gain',[*c,'adult_u3'])
        fit(name+'_'+label+'_nonlinear',a,'later','net_gain',[*c,'initial_squared','net_change_sq'])
for cut in [5,10,15,20]:
    fit('no_extreme_'+str(cut),p[p.net_change.abs()<=cut])
    fit('no_extreme_rise_'+str(cut),p[p.net_change.between(0.0001,cut)])
    fit('no_extreme_fall_'+str(cut),p[p.net_change.between(-cut,-0.0001)])
    p['capped']=p.net_change.clip(-cut,cut)/5
    fit('capped_'+str(cut),p,predictor='capped')
save('splits.csv')
