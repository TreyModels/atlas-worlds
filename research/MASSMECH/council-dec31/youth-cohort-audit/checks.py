from rebuild import *
q=x[x.survey_signal.notna()].copy()
combined=x[x.reported_signal.notna()].copy()
observed_factors=['initial','gap','survey0','gdp_log0','growth']
reported_factors=['initial','gap','reported_u0','gdp_log0','growth']
for tag,h in [('observed',q),('national',combined)]:
    col='survey_signal' if tag=='observed' else 'reported_signal'
    c=observed_factors if tag=='observed' else reported_factors
    for label,v in [('all',h),('same',h[h.same]),('switch',h[h.switch]),('prior2020',h[h.end<2020]),
                    ('high',h[h.income.eq('High income countries')]),('lowmiddle',h[~h.income.eq('High income countries')]),
                    ('LFS',h[h.same_lfs]),('ECLAC',h[h.program_pair.eq('ECLAC_ECLAC')])]:
        name=tag+'_'+label
        fit(name+'_model',v)
        fit(name+'_reported',v,signal=col,controls=c)
        if label=='all':
            fit(name+'_model_FE',v,effects=('year','code'))
            fit(name+'_reported_FE',v,signal=col,controls=c,effects=('year','code'))
            fit(name+'_reported_common_ctrl',v,signal=col)
            fit(name+'_model_common_ctrl',v,controls=c)
            fit(name+'_model_fixed_program',v,effects=('year','program_pair'))
            fit(name+'_reported_fixed_program',v,signal=col,controls=c,effects=('year','program_pair'))
            fit(name+'_reported_at_model_dates',v,signal=col,controls=c,outcome='model_change')
            fit(name+'_model_at_model_dates',v,outcome='model_change')
for label,v in [('same',q[q.same]),('all',q)]:
    fit('survey_'+label+'_youth_difference',v,signal='survey_diff')
    fit('survey_'+label+'_adult',v,signal='survey_adult_signal',controls=['initial','gap','survey_adult0','gdp_log0','growth'])
    fit('survey_'+label+'_youth_vs_adult',v,signal='survey_excess',controls=['initial','gap','survey_excess0','gdp_log0','growth'])
    fit('survey_'+label+'_youth_and_adult',v,signal='survey_signal',controls=[*observed_factors,'survey_adult0','survey_adult_signal'])
fit('no_survey_observations',x[x.survey_signal.isna()])
fit('no_national',x[x.reported_signal.isna()])
fit('no_survey_or_national',x[x.reported_signal.isna()&x.survey_signal.isna()])
fit('survey_and_national',x[x.reported_signal.notna()&x.survey_signal.notna()])
fit('survey_and_national_survey',x[x.reported_signal.notna()&x.survey_signal.notna()],signal='survey_signal',controls=observed_factors)
fit('survey_and_national_national',x[x.reported_signal.notna()&x.survey_signal.notna()],signal='reported_signal',controls=reported_factors)
for label,v in [('all',x),('same',x[x.same]),('observed',q),('observed_same',q[q.same])]:
    for outcome in ['change','model_change']:
        s=label+'_'+outcome+'_'
        fit(s+'ordinary',v,outcome=outcome)
        fit(s+'country_fe',v,outcome=outcome,effects=('year','code'))
        fit(s+'program_switch',v,outcome=outcome,effects=('year','program_pair'))
        fit(s+'program_country',v,outcome=outcome,effects=('year','country_program'))
        fit(s+'region_time',v,outcome=outcome,effects=('region_year',))
        fit(s+'duration_time',v,outcome=outcome,effects=('year','duration','gap'))
        fit(s+'elapsed_time',v,outcome=outcome,effects=('gap_year',),controls=[k for k in factors if k!='gap'])
        fit(s+'lag_nonlinear',v,outcome=outcome,controls=[*factors,'initial_squared'])
        fit(s+'without_lagged_outcome',v,outcome=outcome,controls=factors[1:])
        fit(s+'equal_observations',v,outcome=outcome,equal=False)
        fit(s+'annualized',v,signal='equivalent_signal',outcome='equivalent_annual') if outcome=='change' else None
        fit(s+'initial_programme_by_year',v,outcome=outcome,effects=('year','program0','program1'))
        fit(s+'adult_change',v,outcome=outcome,controls=[*factors,'adult_u0','adult_delta'])
for tag,h in [('all',x),('same',x[x.same]),('not_other',x[x.program0.ne('other')&x.program1.ne('other')]),
              ('switch',x[x.switch]),('unknown',x[x.program0.eq('other')|x.program1.eq('other')]),
              ('same_LFS',x[x.same_lfs]),('same_EU_LFS',x[x.program_pair.eq('EU-LFS_EU-LFS')]),
              ('same_ECLAC',x[x.program_pair.eq('ECLAC_ECLAC')]),('DHS_MICS',x[x.national]),('DHS_MICS_same',x[x.national&x.same]),
              ('non_EU_LFS',x[x.program0.ne('EU-LFS')&x.program1.ne('EU-LFS')]),('non_LFS',x[~x.program0.isin(['EU-LFS','LFS'])&~x.program1.isin(['EU-LFS','LFS'])]),
              ('low_middle',x[x.income.ne('High income countries')]),('high',x[x.income.eq('High income countries')]),
              ('non_Europe',x[~x.region.str.contains('Europe')]),('non_China',x[x.code.ne('CHN')])]:
    fit(tag+'_primary',h)
    fit(tag+'_same_year',h,signal='lag0_delta',controls=['initial','gap','lag0_0','gdp_log0','growth']) if 'lag0_delta' in h else None
    fit(tag+'_FE',h,effects=('year','code'))
    fit(tag+'_model',h,outcome='model_change')
    fit(tag+'_model_FE',h,outcome='model_change',effects=('year','code'))
for name in ['EU-LFS','LFS','ECLAC','MICS','DHS','other']:
    h=x[x.program0.ne(name)&x.program1.ne(name)]
    fit('leave_'+name,h)
    fit('leave_'+name+'_FE',h,effects=('year','code'))
for gap in [3,4,5,6]:
    h=x[x.gap==gap]
    fit('gap_'+str(gap),h,controls=[k for k in factors if k!='gap'])
    fit('gap_'+str(gap)+'_FE',h,controls=[k for k in factors if k!='gap'],effects=('year','code'))
fit('interaction_programme_switch',x,signal='interact_program',controls=[*factors,'signal','programme_change'])
fit('interaction_overlap',x,signal='interact_overlap',controls=[*factors,'signal','overlap'])
fit('interaction_same_programme',x[x.program0.ne('other')&x.program1.ne('other')],signal='interact_program',controls=[*factors,'signal','programme_change'])
resultsfile('checks.csv')
print('By programme and evidence')
print(x.groupby(['program_pair']).agg(n=('code','size'),economies=('code','nunique'),observed=('survey_signal','count'),mean=('change','mean')).sort_values('n',ascending=False).head(12))
print('By income and observed availability')
print(x.groupby(['income','same']).agg(n=('code','size'),countries=('code','nunique'),observed=('survey_signal','count')))
print(x.groupby('same').agg(n=('code','size'),observed=('survey_signal','count'),national=('reported_signal','count')))
print('Survey source IDs',q.source.str.split(':').str[0].value_counts().to_dict())
