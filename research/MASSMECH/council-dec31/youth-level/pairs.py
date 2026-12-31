"""Construct same-source youth education contrasts and reconcile independent rates."""
from pathlib import Path
import pandas as pd
import numpy as np
out=Path(__file__).resolve().parent
d=pd.read_csv(out/'observed.csv.gz',keep_default_na=False)
d['type']=d['type'].replace({'uy':'u','ey':'e','py':'p'})
d['notes']=d.source_note+'|'+d.indicator_note+'|'+d.class_note
index=['code','year','source','age']
d=d[d.clean].copy()
assert not d.duplicated(index+['education','type']).any()
def wide(z,key):
    v=z.pivot(index=index,columns=['type','education'],values=key)
    v.columns=[a+'_'+b for a,b in v.columns]
    return v
v=wide(d,'value')
notes=wide(d,'notes')
a=v.reset_index()
a['income']=a.code.map(d.drop_duplicates('code').set_index('code').income)
a['lmic']=a.income.isin(['Low income countries','Lower middle income countries','Upper middle income countries'])
a['source_group']=a.source.str.split(':').str[0]
a['usable']=a[['u_intermediate','u_advanced','e_intermediate','e_advanced','p_intermediate','p_advanced']].notna().all(axis=1)
for edu in ['intermediate','advanced','upper']:
    a['unemp_pop_'+edu]=a['p_'+edu]*a['u_'+edu]/100
    a['identity_'+edu]=a['p_'+edu]-a['unemp_pop_'+edu]-a['e_'+edu]
    a['note_'+edu]=a.set_index(index).index.map(notes['u_'+edu].to_dict())
a['consistent']=a[['identity_intermediate','identity_advanced']].abs().le(.05).all(axis=1)&a.usable
a['exact']=a.consistent&a.identity_upper.abs().le(.05)
a['grades']=a.age.ne('15-24')
a['rates_match']=True
for edu in ['intermediate','advanced']:
    a['implied_u_'+edu]=100*a['u_count_'+edu]/a['p_count_'+edu].where(a['p_count_'+edu]>0)
    a['implied_e_'+edu]=100*a['e_count_'+edu]/a['pop_'+edu].where(a['pop_'+edu]>0)
    a['implied_p_'+edu]=100*a['p_count_'+edu]/a['pop_'+edu].where(a['pop_'+edu]>0)
    for term in ['u','e','p']:
        a['rates_match'] &= (a['implied_'+term+'_'+edu]-a[term+'_'+edu]).abs().le(.05)
for label in ['intermediate','upper']:
    for key in ['u','e','p','unemp_pop','neet']:
        if key+'_'+label in a:
            a['gap_'+key+'_'+label]=a[key+'_'+label]-a[key+'_advanced']
a.to_csv(out/'panel.csv.gz',index=False,compression={'method':'gzip','mtime':0})
print(a.groupby('age')[['usable','consistent','exact','rates_match']].sum())
print(a.query('usable').groupby('age').code.nunique())
print(a.query("age=='15-24' and exact").code.nunique())
print(a.query("consistent and code=='CHN'")[['age','year','u_intermediate','u_advanced','e_intermediate','e_advanced','p_intermediate','p_advanced']].round(2).to_string(index=False))
