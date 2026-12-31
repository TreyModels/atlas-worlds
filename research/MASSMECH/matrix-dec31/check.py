from matrix import *
from changes import did,finish
choices={'primary_teachers_5':['primary_pupils','primary_completion','primary_gross','primary_age','primary_non_survival'],
         'secondary_budget_5':['upper_teachers','upper_pupils','upper_gross','upper_completion'],
         'lower_completion_3':['upper_pupils','upper_gross','upper_age','upper_completion'],
         'upper_completion_3':['fertility','wage_emp','farm','gdp_pc','urban','tertiary_premium'],
         'tertiary_gross':['upper_real_pay','upper_prime_paid','tertiary_premium','upper_expected_pay'],
         'fertility':['upper_completion','upper_pupils','upper_gross'],
         'upper_teachers_5':['upper_pupils','upper_gross','upper_completion','upper_age']}
for x,tr,co,base,rule in contrasts():
    if x not in choices:continue
    for y in choices[x]:
        j=list(names).index(y)
        z=pd.DataFrame(dict(code=p.country,t=p.year,region=p.region,income=np.log(p.income_base),base=a[:,j],treated=tr,earlier=before[:,j],during=delta[:,j],later=after[:,j],lmic=p.lmic))
        z=z.loc[tr|co].dropna(subset=['earlier','during','later'])
        for scope,g in [('all',z),('LMIC',z[z.lmic])]:
            for label,pre,post in [('before_to_during','earlier','during'),('before_to_after','earlier','later'),('during_to_after','during','later')]:
                did(g.assign(pre=g[pre],post=g[post]),x,scope,y,label)
finish('checks')
