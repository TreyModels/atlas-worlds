"""Reconcile China ministry bulletins and decompose annual entrant counts."""
from pathlib import Path
import pandas as pd
import numpy as np
out=Path(__file__).resolve().parent
a=pd.read_csv(out/'annual.csv').set_index('year')
b=pd.read_csv(out/'tables.csv').set_index('year')
assert a.index.is_unique and b.index.is_unique
assert list(a.index)==list(range(2015,2025))
for key in ['junior_graduates','ordinary_entrants','vocational_bulletin']:
    error=a.loc[b.index,key]*10000-b[key]
    assert error.abs().max()<=50.01,(key,error)
for year,v in b.technical_entrants.dropna().items():
    assert abs(v-a.loc[year,'technical_entrants']*10000)<=100
x=a.copy()
for key in ['junior_graduates','ordinary_entrants','vocational_bulletin','technical_entrants']:
    x[key]=b[key].fillna(10000*a[key])/10000
x['table_source']=b.table_source
x['technical_source']=np.where(x.index<=2020,b.table_source,a.technical_source)
x['vocational_narrow']=x.vocational_bulletin-x.technical_entrants.where(x.technical_scope=='included',0)
x['vocational_broad']=x.vocational_narrow+x.technical_entrants
x['ordinary_per_graduate']=100*x.ordinary_entrants/x.junior_graduates
for name in ['narrow','broad']:
    x['total_'+name]=x.ordinary_entrants+x['vocational_'+name]
    x['entry_'+name]=100*x['total_'+name]/x.junior_graduates
    x['ordinary_share_'+name]=100*x.ordinary_entrants/x['total_'+name]
assert abs(x.loc[2021,'vocational_narrow']-x.loc[2020,'vocational_narrow']-4.38)<.005
x.to_csv(out/'harmonized.csv',float_format='%.6f')
rows=[]
for name in ['narrow','broad']:
    for y0,y1 in [(2015,2024),(2015,2020),(2018,2024),(2020,2024),(2020,2021),(2021,2024)]+[(k,k+1) for k in range(2015,2024) if k!=2020]:
        r,s=x.loc[y0],x.loc[y1]
        j0,j1=r.junior_graduates,s.junior_graduates
        t0,t1=r['total_'+name],s['total_'+name]
        e0,e1=t0/j0,t1/j1
        q0,q1=r.ordinary_entrants/t0,s.ordinary_entrants/t1
        total_cohort=(j1-j0)*(e0+e1)/2
        total_entry=(e1-e0)*(j0+j1)/2
        record=dict(start=y0,end=y1,scope=name,graduates=j1-j0,total=t1-t0,total_cohort=total_cohort,
                    total_entry=total_entry,total_fixed_start=(j1-j0)*e0,
                    entry_change_pp=100*(e1-e0),track_change_pp=100*(q1-q0))
        assert np.isclose(t1-t0,total_cohort+total_entry)
        for label,share0,share1 in [('ordinary',q0,q1),('vocational',1-q0,1-q1)]:
            sbar=(share0+share1)/2
            count=t1*share1-t0*share0
            cohort=sbar*total_cohort
            intensity=sbar*total_entry
            track=(share1-share0)*(t0+t1)/2
            assert np.isclose(count,cohort+intensity+track)
            record.update({label:count,label+'_cohort':cohort,label+'_entry':intensity,label+'_track':track})
        rows.append(record)
res=pd.DataFrame(rows)
res.to_csv(out/'decomposition.csv',index=False,float_format='%.6f')
print(res.query('start==2015 and end==2024').round(2).to_string(index=False))
print(x[['junior_graduates','ordinary_entrants','vocational_narrow','vocational_broad','entry_broad','ordinary_share_broad']].round(2).to_string())
