from audit import *
a=primary.copy()
b=base(assemble('feb'))
a['school_move']=a.net3-a.net
a['participant_delta']=(a.age3-a.outside3)-(a.age-a.outside)
a['participant_change']=(a.age3-a.outside3)/(a.age-a.outside)
a['count_from_outside']=20*np.log(a.participant_change)
a['part_baseline']=100*np.log(a.age-a.outside)
a['k_members']=(a.age3*a.net3/100-a.age*a.net/100)*20/a.age
a['count_held_baseline']=a.net*a.age/100
a['ratio_as_held']=(a.roll3-a.roll)*20/a.age
a['derived_age_3']=(a.age3-a.age)*20/a.age
a['base_net_log']=100*np.log(a.net)
a['ratio_held_growth']=a.net_gain*a.age3/a.age
a['official_size']=a.age/1e6
a['former_stage_count']=a.level_count
a['stage_gap']=a.gross-a.net
a['change_gap']=a.gross_gain-a.net_gain
a['age_at_end']=a.entry+a.duration-1
a['final_age_3']=a.entry3+a.duration3-1
a['starting_age']=a.entry
a['cohort_label']=a.age_at_end.astype(str)+'_'+a.entry.astype(str)
a['net_pop_count']=(a.age3*a.net3/100-a.age*a.net/100)*20/a.age
a['ratio_eligible']=a.net_gain*((a.age3+a.age)/(a.age*2))
a['ratio_demographic']=a.age_diff*(a.net3+a.net)/200/5
a['agree']=a.valid.eq(True)&a.valid3.eq(True)
a['no_extreme_cohort']=a.age_diff.abs().le(5)
a['last_age_stable']=a.age_at_end.eq(a.final_age_3)
a['no_cohort_flip']=a.age_diff.abs().le(5)&a.same
a['initial_age_fall']=a.age_diff.lt(0)
a['max_stable']=a.all_years&a.valid1.eq(True)&a.valid2.eq(True)
a['age_coverage_constant']=a.entry.eq(a.entry6)&a.duration.eq(a.duration6)&a.all_years
a['six_year_calendar']=a.age_coverage_constant & a.entry.eq(a.entry4)&a.entry.eq(a.entry5)&a.duration.eq(a.duration4)&a.duration.eq(a.duration5)
a['clean_all_years']=a.clean_pair&a.clean1.eq(True)&a.clean2.eq(True)
a['effective']=a.clean_all_years&a.max_stable
a['delayed_gross']=a.gross6-a.gross3
a['delayed_net']=a.net6-a.net3
a['base_year_unemployment']=a.youth_u
a['full_coverage']=a.gross.between(1,175)&a.gross3.between(1,175)
a['common_age']=a.age_gain.notna()&a.level_gain.notna()&a.full_coverage
a['frozen_net']=a.net_gain
a['survey_change']=a.net_gain
a['prior_youth']=a['youth_u-3']
a['current_member']=a.age_gain
a['previous_n']=a.net-a['net-3']
a['later_n']=a.net6-a.net3
a['stable_stage']=a.entry.eq(a.entry3)&a.duration.eq(a.duration3)
a['fraction']=a.participant_count/a.age
a['calendar_year']=a.year
assert a.agree.all()
print('Number of net-gap records with school values',a.groupby(['same','all_years','max_stable','clean_all_years']).size().to_string())
print('Coverage',len(a),len(b),a.common_age.sum(),a.full_coverage.sum())
print('Net participants max difference',np.max(abs(a.count_from_outside-a.age_gain)))
for label,q in [('primary',a),('same',a[a.same]),('full_stable',a[a.all_years]),('complete',a[a.max_stable]),
                ('strict',a[a.effective]),('six_year',a[a.six_year_calendar]),('official_age',a[a.last_age_stable]),
                ('same_age_and_size',a[a.no_cohort_flip]),('same_age_positives',a[a.same&a.net_gain.gt(0)]),
                ('same_ages_and_both_rise',a[a.same&a.net_gain.gt(0)&a.gross_gain.gt(0)]),
                ('same_age_all_measures',a[a.same&a.net_gain.gt(0)&a.gross_gain.gt(0)&a.age_gain.gt(0)&a.level_gain.gt(0)]),
                ('nonshrinking',a[a.same&~a.initial_age_fall]),('nonshrinking_up',a[a.same&~a.initial_age_fall&a.net_gain.gt(0)]),
                ('changes',a[~a.same]),('same_age_population_shrinks',a[a.same&a.initial_age_fall])]:
    for outcome in ['later','gap']:
        x=filter_data(q,['gross_gain','level_gain','age_gain','net_gain','gross','any_count','level_count',outcome])
        if len(x)<45:continue
        for basis,features in [('anchor',control),('start',start_control)]:
            prefix=label+'_'+outcome+'_'+basis+'_'
            fit(prefix+'net',x,response=outcome,controls=features)
            fit(prefix+'total_count',x,response=outcome,predictor='level_gain',controls=['level_count',*features[1:]])
            fit(prefix+'age_count',x,response=outcome,predictor='age_gain',controls=['any_count',*features[1:]])
            fit(prefix+'gross',x,response=outcome,predictor='gross_gain',controls=['gross',*features[1:]])
            fit(prefix+'symmetric_count',x,response=outcome,predictor='k_members',controls=features)
            fit(prefix+'symmetric_level',x,response=outcome,predictor='ratio_as_held',controls=['gross',*features[1:]])
            fit(prefix+'net_subtract_gross',x,response=outcome,predictor='change_gap',controls=[*features,'gross','gross_gain'])
            fit(prefix+'age_count_plus_roll',x,response=outcome,predictor='age_gain',controls=['any_count','level_count','level_gain',*features[1:]])
            fit(prefix+'roll_plus_age_count',x,response=outcome,predictor='level_gain',controls=['any_count','level_count','age_gain',*features[1:]])
            fit(prefix+'net_and_gross',x,response=outcome,predictor='net_gain',controls=[*features,'gross_gain','gross'])
            fit(prefix+'gross_and_net',x,response=outcome,predictor='gross_gain',controls=[*features,'net_gain','gross'])
            fit(prefix+'count_check',x,response=outcome,predictor='count_from_outside',controls=['part_baseline',*features[1:]])
            fit(prefix+'net_and_pop',x,response=outcome,predictor='net_gain',controls=[*features,'derived_age_3'])
    if label in ['primary','same','strict','complete']:
        fit(label+'_original',q,'net_change','after')
        fit(label+'_prospective',q)
        fit(label+'_gap',q,'gap')
for label,x in [('feb',b),('nov',a)]:
    fit(label+'_original',x,'net_change','after')
    fit(label+'_prospective',x)
    fit(label+'_gap',x,'gap')
    fit(label+'_rise',x[x.net_gain>0])
    fit(label+'_fall',x[x.net_gain<0])
both=a.merge(b[['code','year','net','net3','net_gain','net_change','same','age_diff','gross_gain','age_gain','age','age3','entry','duration']].add_prefix('feb_').rename(columns={'feb_code':'code','feb_year':'year'}),on=['code','year'],how='inner',validate='1:1')
both['same_measure']=both.net.sub(both.feb_net).abs().le(.01)&both.net3.sub(both.feb_net3).abs().le(.01)
both['no_measure_shift']=both.same_measure&both.age.eq(both.feb_age)&both.age3.eq(both.feb_age3)
both['stable_sign']=both.net_gain.gt(0).eq(both.feb_net_gain.gt(0))
both['age_same']=both.entry.eq(both.feb_entry)&both.duration.eq(both.feb_duration)
both['change_diff']=both.net_change-both.feb_net_change
print('Vintage agreement',len(both),both[['same_measure','no_measure_shift','stable_sign','age_same']].sum().to_dict())
print('Net shift',both.change_diff.abs().quantile([.5,.9,.95,.99,1]).to_dict())
for name,s in [('both',both),('same_measure',both[both.same_measure]),('same_measure_and_age',both[both.no_measure_shift]),
               ('stable_sign',both[both.stable_sign]),('same_calendars',both[both.same&both.feb_same]),('small_revisions',both[both.change_diff.abs()<=1])]:
    fit(name+'_nov',s)
    fit(name+'_feb',s,predictor='feb_net_gain',controls=['feb_net','youth_u3','gdp_log','growth','feb_age_diff'])
    fit(name+'_nov_original',s,response='net_change',predictor='after')
    fit(name+'_feb_original',s,response='feb_net_change',predictor='after',controls=['feb_net','youth_u3','gdp_log','growth','feb_age_diff'])
    fit(name+'_nov_gap',s,response='gap')
    fit(name+'_feb_gap',s,response='gap',predictor='feb_net_gain',controls=['feb_net','youth_u3','gdp_log','growth','feb_age_diff'])
save('calendar.csv')
