from matrix import *
from changes import did, finish
# Matched trajectories keep the same countries and calendar weights for all three changes.
choices={
    'primary_teachers_5':['primary_pupils','primary_completion','primary_non_survival','primary_repeat','primary_grade1_loss','primary_gross','primary_age'],
    'upper_teachers_5':['upper_pupils','upper_gross','upper_completion','upper_age'],
    'secondary_budget_5':['upper_teachers','upper_pupils','upper_gross','upper_completion'],
    'lower_completion_3':['upper_pupils','upper_gross','upper_age','upper_teachers','upper_completion'],
    'upper_completion_3':['fertility','wage_emp','farm','gdp_pc','urban','secondary_premium','tertiary_premium'],
    'tertiary_gross':['upper_real_pay','upper_prime_paid','upper_prime_informal','upper_skilled','tertiary_premium','upper_expected_pay'],
    'farm':['upper_completion','lower_completion','upper_pupils','fertility','wage_emp'],
    'urban':['upper_completion','lower_completion','upper_pupils','fertility','wage_emp'],
    'fertility':['primary_completion','lower_completion','upper_completion','upper_pupils','upper_gross'],
    'aid':['primary_teachers','primary_pupils','primary_gross','primary_completion'],
    'primary_budget_5':['primary_teachers','primary_pupils','primary_gross','primary_completion'],
    'wage_emp':['upper_completion','lower_completion','upper_pupils','fertility'],
    'upper_gross_3':['upper_prime_paid','upper_real_pay','fertility','farm','wage_emp','tertiary_gross'],
    'primary_completion_3':['lower_pupils','lower_gross','fertility','wage_emp','farm'],
    'lower_gross_3':['upper_pupils','upper_gross','fertility','farm','wage_emp'],
    'primary_gross_3':['lower_pupils','lower_gross','fertility','farm','wage_emp']}
for x,tr,co,base,rule in contrasts():
    if x not in choices:continue
    for y in choices[x]:
        j=list(names).index(y)
        frame=pd.DataFrame(dict(code=p.country,t=p.year,region=p.region,income=np.log(p.income_base),base=a[:,j],treated=tr,
                   earlier=before[:,j],during=delta[:,j],later=after[:,j],lmic=p.lmic))
        frame=frame.loc[tr|co].dropna(subset=['earlier','during','later'])
        for scope,z in [('all',frame),('LMIC',frame[frame.lmic])]:
            for label,pre,post in [('before_to_during','earlier','during'),('before_to_after','earlier','later'),('during_to_after','during','later')]:
                f=z.assign(pre=z[pre],post=z[post])
                for mode in ['year','region','matched']:
                    did(f,x,scope,y,label,mode)
finish('trajectories')
