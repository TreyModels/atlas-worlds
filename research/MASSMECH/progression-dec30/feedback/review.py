import pandas as pd,numpy as np
s=pd.read_csv('cases.csv')
s['required_completion']=s.completion2*s.age2/s.age3
s['gap_pp']=s.required_completion-s.completion3
s['model_expected']=s.roll2*s.age3/s.age2*s['CR.MOD.2_b']/s['CR.MOD.2_a']-s.roll2
s['model_unexplained']=s.growth-s.model_expected
s['general_change']=s.growth-s.voc_change
s['public_change']=s.growth-s.private_change
s['source_conflict']=s.id=='THA-2013'
s['national_growth']=s.growth.where(~s.source_conflict,1921483-2136981)
s['admissions_proxy_change']=100*(s.roll3/s.roll2*s.age2/s.age3*s.completion2/s.completion3-1)
s['model_admissions_proxy_change']=100*(s.roll3/s.roll2*s.age2/s.age3*s['CR.MOD.2_a']/s['CR.MOD.2_b']-1)
s['model_shortfall']=s.model_expected<=0
s['model_explains_all']=s.model_expected>=s.growth
s['duration_change']=s['999978_change']
s['teacher_change']=s['20170_change']
s['upper_completion_change']=s['CR.3_change']
s['upper_attendance_change']=s['NART.3_change']
s['upper_age_enrolled_change']=s['NERT.3.CP_change']
s['upper_completion_model_change']=s['CR.MOD.3_change']
s['same_year_source_match']=s.roll2.eq(s['20070_a'])&s.roll3.eq(s['20070_b'])
assert s.same_year_source_match.all()
assert len(s)==46 and s.shortfall.sum()==17
s=s.sort_values(['iso','second_start'])
z=pd.read_csv('annual.csv').set_index(['iso','year'])
for lag in [0,1,2,3,4,5,6]:
    vals=[]
    for field in ['second_start','last']:
        vals.append(z['CR.MOD.2'].reindex(pd.MultiIndex.from_arrays([s.iso,s[field]+lag])).values)
    s[f'expected_lag{lag}']=s.roll2*s.age3/s.age2*vals[1]/vals[0]-s.roll2
s['age_group_enrolled_change']=(s.age3*s['NERT.3.CP_b']-s.age2*s['NERT.3.CP_a'])/100
s['age_group_attending_change']=(s.age3*s['NART.3_b']-s.age2*s['NART.3_a'])/100
s['change_lower_enrolment']=s['20064_change']
s['net_change_total_secondary']=s['20064_change']+s.growth
s['model_shortfall']=s.model_expected.le(0).where(s.model_expected.notna())
s['model_explains_all']=s.model_expected.ge(s.growth).where(s.model_expected.notna())
s['national_check']=np.where(s.source_conflict,'Thailand OEC Table 7.6','')
s.to_csv('audit.csv',index=False)
fields=['iso','second_start','last','growth','national_growth','gap_pp','model_expected','expected_lag4','model_unexplained','voc_change','general_change','private_change','public_change','teacher_change','upper_completion_change','upper_attendance_change','upper_age_enrolled_change','age_group_enrolled_change','age_group_attending_change','duration_change','change_lower_enrolment','net_change_total_secondary']
s[fields+['shortfall']].round(2).to_csv('all46.csv',index=False)
s.loc[s.shortfall,fields].round(2).to_csv('seventeen.csv',index=False)
