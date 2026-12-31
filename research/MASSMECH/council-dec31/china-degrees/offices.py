"""Contrast fixed offices with changes in the set and volume of recruitment notices."""
from pathlib import Path
import os
import sys
import pandas as pd
import numpy as np
root=Path(__file__).resolve().parent
source=root.parent/'china-hiring'
sys.path.insert(0,str(source))
from linkage import extract_all
from notices import classify
from places import eligibility


def allocation(d,key,measure,year0,year1):
    sub=d.loc[d.year.isin([year0,year1])].copy()
    sub['allowed']=sub[measure]*sub.openings
    data=sub.groupby(['year',key]).agg(total=('openings','sum'),allowed=('allowed','sum'))
    a,b=[data.loc[y] for y in [year0,year1]]
    x=a.join(b,how='inner',lsuffix='0',rsuffix='1')
    start=x.allowed0/x.total0
    end=x.allowed1/x.total1
    within=(end-start)*(x.total0+x.total1)/2
    volume=(start+end)*(x.total1-x.total0)/2
    entered=b.loc[~b.index.isin(a.index),'allowed'].sum()
    exited=a.loc[~a.index.isin(b.index),'allowed'].sum()
    change=b.allowed.sum()-a.allowed.sum()
    assert np.isclose(change,within.sum()+volume.sum()+entered-exited)
    return dict(group=key,measure=measure,first=year0,last=year1,common=len(x),
                first_units=len(a),last_units=len(b),coverage0=x.total0.sum()/a.total.sum(),
                coverage1=x.total1.sum()/b.total.sum(),allowed0=a.allowed.sum(),allowed1=b.allowed.sum(),
                allowed_common0=x.allowed0.sum(),allowed_common1=x.allowed1.sum(),
                change=change,within=within.sum(),volume=volume.sum(),new=entered,exited=exited,
                lost_all=((x.allowed0>0)&(x.allowed1==0)).sum(),
                gained_any=((x.allowed0==0)&(x.allowed1>0)).sum())


def main():
    os.chdir(source)
    d=eligibility(classify(extract_all()))
    d['unit']=d.dept_key+'|'+d.unit_key
    d['office']=d.unit+'|'+d.region
    d['sector']=np.where(d.tax,'tax','non-tax')
    d['location_title']=d.office+'|'+d.title
    d['fixed_duty']=d.office+'|'+d.desc
    d['fixed_requirements']=d.strict+'|'+d.major+'|'+d.experience
    rows=[]
    for key in ['sector','dept_key','unit','office','location_title','fixed_duty','strict','fixed_requirements']:
        for m in ['junior_possible','junior_no_degree','bachelor_possible','graduate_minimum']:
            for start,end in [(2020,2026),(2021,2026),(2020,2024),(2020,2025)]:
                rows.append(allocation(d,key,m,start,end))
    results=pd.DataFrame(rows)
    results.round(5).to_csv(root/'offices.csv',index=False)
    print(results.query("measure=='junior_possible' and first==2020 and last==2026").round(3).to_string(index=False))


if __name__=='__main__':
    main()
