from rebuild import *
import re
def clean_name(s):
    if pd.isna(s):return ''
    s=s.lower().split('the survey collected data')[0]
    s=re.sub(r'\b(?:19|20)\d\d(?:[–/-]\d{2,4})?\b','',s)
    return re.sub(r'[^\w]+','',s)
x['name0']=x.source0.map(clean_name)
x['name1']=x.source1.map(clean_name)
x['same_name']=x.name0.eq(x.name1)&x.name0.ne('')
x['own_survey']=x.source0.str.contains('ILO Harmonized Microdata|EU-LFS',na=False)&x.source1.str.contains('ILO Harmonized Microdata|EU-LFS',na=False)
x['lfs_overlap']=x.program0.isin(['LFS','EU-LFS'])|x.program1.isin(['LFS','EU-LFS'])
x['survey_signal_available']=x.survey_signal.notna()
x['is_LMIC']=~x.income.eq('High income countries')
x['observed_before_model']=x.survey_signal_available&x.same
x['joint_survey']=x.own_survey&x.lfs_overlap
x['no_joint']=~x.own_survey&~x.lfs_overlap
x['reclass']=x.same_name | x.same
x['year_pair']=x.year.astype(str)+'_'+x.end.astype(str)
x['any_revised']=x.source0.str.contains('revised|break|classification',case=False,na=False)|x.source1.str.contains('revised|break|classification',case=False,na=False)
x['overlap_flag']=x.overlap.gt(0)
x['program_interaction']=x.signal*x.same.astype(float)
x['unknown']=x.program0.eq('other')|x.program1.eq('other')
x['keyflag']=x.same.astype(float)
x['known']=~x.unknown
x['keyswap']=x.switch.astype(float)
x['overlap_signal']=x.signal*x.overlap_flag.astype(float)
x['has_both']=x.groupby('code').same.transform('sum').gt(1)&x.groupby('code').switch.transform('sum').gt(1)
x['mean_gap']=x.gap-x.groupby('code').gap.transform('mean')
x['single_source_id']=x.source.str.startswith('BA:',na=False)
x['signal_both']=x.signal-x.survey_signal
x['age_years']=x.entry+x.duration-1
x['age_distribution']=x.age_years.astype(str)+'-'+x.duration.astype(str)
x['constant_cohort']=x.groupby('code').age_distribution.transform('nunique').eq(1)
x['model_diff']=x.model_change-x.change
x['unemployment_adult']=x.adult_delta/5
x['country_yeartrend']=x.year-x.groupby('code').year.transform('min')
x['alternate_year']=x.end
x['LMIC_dhs']=x.is_LMIC&x.national
x['survey_overlap']=x.survey_signal_available&x.own_survey
x['different_source']=x.survey_signal_available&~x.own_survey
x['degree_shift']=x.first1-x.last0
x['school_alignment']=x.last1-x.year
x['same_income']=x.same&x.is_LMIC
x['program_families']=x.program_pair.str.replace('EU-LFS','LFS')
x['family_same']=x.program0.str.replace('EU-LFS','LFS').eq(x.program1.str.replace('EU-LFS','LFS'))&x.known
x['same_series']=x.same_name&x.same
x['both_other']=x.program_pair.eq('other_other')
x['three_year']=x.gap.eq(3)
x['survey_state']=x.survey_signal_available.astype(float)
print(x.groupby(['same_name','same','survey_signal_available']).size())
for name,a in [('name',x[x.same_name]),('strict',x[x.same_series]),('same_family',x[x.family_same]),
               ('nojoint',x[x.no_joint]),('joint',x[x.joint_survey]),('non_lfs',x[~x.lfs_overlap]),('no_joint_same',x[x.no_joint&x.same]),
               ('joint_same',x[x.joint_survey&x.same]),('strict_dhs',x[x.same_name&x.national]),('same_alt',x[x.same&~x.same_name]),
               ('no_other',x[x.known]),('no_other_switch',x[x.known&x.switch]),('no_other_same',x[x.known&x.same]),
               ('balanced_same',x[x.has_both&x.same]),('balanced_switch',x[x.has_both&x.switch]),
               ('complete',x[x.single_source_id]),('complete_same',x[x.single_source_id&x.same]),
               ('complete_strict',x[x.survey_signal_available&x.same_series]),('complete_nojoint',x[x.survey_signal_available&x.no_joint]),
               ('complete_joint',x[x.survey_overlap]),('complete_different',x[x.different_source]),
               ('complete_different_same',x[x.different_source&x.same]),('LMIC_same',x[x.same_income]),
               ('LMIC_same_distinct',x[x.same_income&x.separated]),('LMIC_nojoint',x[x.is_LMIC&x.no_joint]),
               ('LMIC_joint',x[x.is_LMIC&x.joint_survey]),('LMIC_HH',x[x.LMIC_dhs]),
               ('LMIC_same_nojoint',x[x.same_income&x.no_joint]),('no_2020',x[x.end<2020]),
               ('same_no_2020',x[x.same&x.end.lt(2020)]),('same_LMIC_no_2020',x[x.same_income&x.end.lt(2020)])]:
    if len(a)<45:continue
    fit(name+'_base',a)
    fit(name+'_country',a,effects=('code','year'))
    fit(name+'_modelled',a,outcome='model_change')
    if a.survey_signal_available.sum()>45:
        c=['initial','gap','survey0','gdp_log0','growth']
        fit(name+'_survey',a,signal='survey_signal',controls=c)
        fit(name+'_survey_FE',a,signal='survey_signal',controls=c,effects=('code','year'))
        fit(name+'_survey_adult_control',a,signal='survey_signal',controls=[*c,'survey_adult0','survey_adult_signal'])
        fit(name+'_survey_adult',a,signal='survey_adult_signal',controls=['initial','gap','survey_adult0','gdp_log0','growth'])
        fit(name+'_survey_youth_excess',a,signal='survey_excess',controls=['initial','gap','survey_excess0','gdp_log0','growth'])
for name,a in [('all',x),('same',x[x.same]),('LMIC',x[x.is_LMIC]),('same_LMIC',x[x.same_income]),('same_ILO',x[x.observed_before_model])]:
    fit(name+'_ending_year',a,effects=('end',))
    fit(name+'_ending_year_country',a,effects=('end','code'))
    fit(name+'_country_yearpair',a,effects=('year_pair','code'),controls=[k for k in factors if k!='gap'])
    fit(name+'_country_programme_yearpair',a,effects=('year_pair','country_program'),controls=[k for k in factors if k!='gap'])
    fit(name+'_same_age',a,effects=('year','age_distribution'))
    fit(name+'_country_year_age',a,effects=('year','age_distribution','code'))
    fit(name+'_own_adult_control',a,controls=[*factors,'adult_u0','adult_delta'])
    fit(name+'_adult',a,signal='unemployment_adult',controls=['initial','gap','adult_u0','gdp_log0','growth'])
    fit(name+'_same_program_magnitude',a,controls=[*factors,'model_initial'])
    fit(name+'_model_gap',a,outcome='model_diff')
    fit(name+'_excl_large_shifts',a[a.change.abs()<=10])
    fit(name+'_excl_largest',a[a.change.abs()<=20])
    fit(name+'_clean_stable',a[a.constant_cohort])
    fit(name+'_year_mod_three',a[a.year%3==0])
    fit(name+'_year_mod_three_1',a[a.year%3==1])
    fit(name+'_year_mod_three_2',a[a.year%3==2])
resultsfile('programmes.csv')
print('Exact name coverage',x.groupby(['same','same_name','is_LMIC']).size())
print('Nominal schooling ages',x.groupby('age_years').size())
print('Start and end dates',x.groupby('year').size().to_dict())
print('Country balance',x.groupby('code').year.size().describe().to_dict())
