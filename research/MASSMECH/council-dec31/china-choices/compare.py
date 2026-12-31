"""Compare entry to master's programmes and applications to the national civil service."""
from pathlib import Path
import pandas as pd

root = Path(__file__).resolve().parent
data = pd.read_csv(root/'inputs.csv').set_index('year')
graduates = pd.read_csv(root.parent/'china-degrees'/'graduates.csv').set_index('year')
jobs = pd.read_csv(root.parent/'china-hiring'/'slots.csv').set_index('year')
unemployment = pd.read_csv(root.parent/'china-youth'/'revised.csv').set_index('month')
assert data.index.is_unique and not graduates.index.has_duplicates
assert jobs.index.is_unique and unemployment.index.is_unique
x = pd.DataFrame(index=data.index)
x['application_year'] = x.index-1
x['exam'] = data.exam_10k*10000
x['admissions'] = data.masters_10k*10000
x['qualified'] = data.qualified_10k*10000
x['openings'] = jobs.openings
x['graduate_only'] = jobs.graduate_minimum
x['bachelor_graduates'] = graduates.academic_bachelor + graduates.vocational_bachelor
x['exam_per_100_bachelors'] = 100*x.exam/x.bachelor_graduates
x['admissions_per_100_bachelors'] = 100*x.admissions/x.bachelor_graduates
x['exam_per_100_admissions'] = 100*x.exam/x.admissions
x['qualified_per_opening'] = x.qualified/x.openings
x['graduate_only_share'] = 100*x.graduate_only/x.openings
x['new_exam'] = x.exam*data.new_percent/100
x['prior_exam'] = x.exam-x.new_exam
x['new_per_100_bachelors'] = 100*x.new_exam/x.bachelor_graduates
for col in unemployment:
    x['september_'+col] = (x.application_year.astype(str)+'-09').map(unemployment[col])
assert (x.new_exam+x.prior_exam-x.exam).dropna().abs().max() < 0.01
assert x.loc[2025:2027,'september_age16_24'].notna().all()
x.to_csv(root/'comparison.csv',float_format='%.8g')
print(x.round(2).to_string())
delta = []
for a,b in [(2019,2023),(2023,2024),(2023,2025),(2023,2026),(2025,2027),(2026,2027)]:
    both = x.loc[[a,b]].dropna(axis=1).drop(columns='application_year')
    for name in both:
        before,after = both[name]
        delta.append(dict(first=a,last=b,measure=name,before=before,after=after,
                          change=after-before,pct_growth=100*(after/before-1)))
pd.DataFrame(delta).to_csv(root/'changes.csv',index=False,float_format='%.8g')

# University competition plans exclude recommendation and separate exams.
# The 2024 total is the 2025 figure less the reported increase.
routes = pd.read_csv(root/'routes.csv').set_index('year')
routes['exam_registrations'] = x.exam
routes['registrations_per_planned_place'] = routes.exam_registrations/routes.exam_places
assert routes.exam_places.diff().iat[-1] == routes.change_professional.iat[-1]+routes.change_academic.iat[-1]
routes.to_csv(root/'competition.csv',float_format='%.8g')
print(routes.drop(columns='source').to_string())
