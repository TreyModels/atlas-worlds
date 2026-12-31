import sqlite3
import pandas as pd
import numpy as np

d=pd.read_csv('source.csv',keep_default_na=False)
db=sqlite3.connect(':memory:')
d.to_sql('resumes',db,index=False)
a=pd.read_sql_query("""
WITH reports AS (
  SELECT ad_id, city, school_req, education, call, h,
         CASE WHEN manager=1 THEN 'manager' WHEN supervisor=1 THEN 'supervisor'
         WHEN secretary=1 THEN 'secretary' WHEN off_support=1 THEN 'off_support'
         WHEN sales_rep=1 THEN 'sales_rep' WHEN retail_sales=1 THEN 'retail_sales' END AS occupation
  FROM resumes
)
SELECT ad_id, city, school_req, min(occupation) AS role,
       count(distinct occupation) AS n_role,
       count(*) AS sent,
       sum(education=0) AS unknown,
       sum(education=4) AS degree,
       sum(education between 1 and 3) AS lower,
       sum(call*(education=4)) AS degree_callback,
       sum(call*(education between 1 and 3)) AS lower_callback,
       sum(call*(education=3)) AS some_callback,
       avg(case when education=4 then call end) -
       avg(case when education between 1 and 3 then call end) AS gap
FROM reports
GROUP BY ad_id
""",db)
x=a.loc[a.school_req.eq('colp')]
print('Degree rule composition')
print(x[['sent','unknown','degree','lower','degree_callback','lower_callback','some_callback']].sum())
print('No reported degree',x.degree.eq(0).sum(),'No reported lower',x.lower.eq(0).sum())
print('Degree-only and no unknown',((x.lower==0)&(x.unknown==0)).sum())
print('Matched ads with callbacks',((x.gap.notna())&(x.degree_callback+x.lower_callback>0)).sum())
print('Below-rule callback profile by degree level')
print(pd.read_sql_query("""
SELECT education, h, count(*) AS sent, sum(call) AS callbacks
FROM resumes WHERE ad_id IN (
  SELECT ad_id FROM resumes WHERE school_req='colp' AND education between 1 and 3 AND call=1
) GROUP BY education,h""",db))
z=a.loc[a.gap.notna() & a.n_role.eq(1)]
s=z.loc[z.school_req.eq('colp')].groupby(['city','role']).gap.agg(['size','mean'])
t=z.loc[z.school_req.eq('')].groupby(['city','role']).gap.agg(['size','mean'])
cells=s.join(t,lsuffix='_degree',rsuffix='_control')
assert len(cells)==9 and cells.size_degree.sum()==17
cells['gap']=cells.mean_degree-cells.mean_control
cells.to_csv('cells.csv')
print(cells.round(3))
results=[]
for k in [1,5,10]:
    f=cells.loc[cells.size_control.ge(k)]
    results.append(dict(sample=f'minimum_{k}',degree_ads=f.size_degree.sum(),control_ads=f.size_control.sum(),
             control_gap=np.average(f.mean_control,weights=f.size_degree),contrast=np.average(f.gap,weights=f.size_degree)))
for omit in cells.index:
    f=cells.drop(omit)
    results.append(dict(sample='omit_'+'_'.join(omit),degree_ads=f.size_degree.sum(),control_ads=f.size_control.sum(),
             control_gap=np.average(f.mean_control,weights=f.size_degree),contrast=np.average(f.gap,weights=f.size_degree)))
pd.DataFrame(results).to_csv('leverage.csv',index=False)
print(pd.DataFrame(results).round(3))
assert abs(np.average(cells.gap,weights=cells.size_degree)-pd.read_csv('occupation.csv').query('sample=="main" and comparison=="none" and coverage=="area"').gap.iloc[0])<1e-8
assert abs(x.gap.mean() - pd.read_csv('within.csv').query('sample=="main" and group=="colp"').gap.iloc[0])<1e-8
assert x.lower_callback.sum()==pd.read_csv('exceptions.csv').query('rule=="colp"').below_calls.iloc[0]
