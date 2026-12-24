"""Exploratory matching of national secondary enrolment windows.

Greedy country-disjoint matching by baseline GER, calendar year and optionally
baseline electricity and DTP. Compares concurrent changes, not causal effects.
"""
import csv
import hashlib
import importlib.util
import json
from pathlib import Path
import numpy as np
import pandas as pd

HERE=Path(__file__).resolve().parent
ROOT=HERE.parent.parent
ARCH=Path.home()/'atlas-work-2026-11-23/lead_verify/mirror/data/data'
DTP=Path.home()/'overnight-research-local/historical/expanded_matrix/owid/dtp.csv'
spec=importlib.util.spec_from_file_location('scan',ROOT/'infrastructure-trajectories/scan.py')
scan=importlib.util.module_from_spec(spec); spec.loader.exec_module(scan)
countries,data=scan.load(ARCH,DTP)
for key in ('wage_emp','emp_agri','gdppc','urban','flfp'):
    filename='gdppc_log' if key=='gdppc' else key
    data[key]={(c,int(y)):float(v) for c,y,v in json.loads((ARCH/(filename+'.json')).read_text()) if c in countries and isinstance(v,(int,float))}
measures=list(data)
records=[]
for c in sorted(countries):
    for y in range(1990,2020,5):
        if not all((c,t) in data[k] for k in scan.MEASURES for t in (y,y+5)):
            continue
        row={'code':c,'year':y}
        for k in measures:
            previous=data[k].get((c,y-5)); a=data[k].get((c,y)); b=data[k].get((c,y+5)); later=data[k].get((c,y+10))
            row[k+'_base']=a
            row[k+'_change']=b-a if a is not None and b is not None else None
            row[k+'_pre']=a-previous if a is not None and previous is not None else None
            row[k+'_post']=later-b if b is not None and later is not None else None
        records.append(row)
d=pd.DataFrame(records)
d.to_csv(Path.home()/'overnight-research-local/astra-inputs/bundle_common_windows.csv',index=False)
# Earliest eligible event per country, limiting analysis to initial secondary
# gross enrolment 30–70 and selecting only a marked rise or a near stall.
v=d[d.sec_base.between(30,70,inclusive='left')].copy()
v['category']=np.where(v.sec_change>=10,'rise',np.where(v.sec_change<=2,'stall','other'))
v=v[v.category!='other'].sort_values(['code','year']).drop_duplicates('code')
v.to_csv(HERE/'eligible.csv',index=False)

def match(extra=False):
    left=v[v.category=='rise'].sort_values(['year','code'])
    right=v[v.category=='stall']
    used=set(); rows=[]
    for _,a in left.iterrows():
        b=right[~right.code.isin(used)].copy()
        b=b[(b.sec_base-a.sec_base).abs()<=5]
        b=b[(b.year-a.year).abs()<=5]
        if extra:
            b=b[(b.electricity_base-a.electricity_base).abs()<=15]
            b=b[(b.dtp3_base-a.dtp3_base).abs()<=15]
        if len(b)==0: continue
        b['distance']=(b.sec_base-a.sec_base).abs()/5+(b.year-a.year).abs()/5
        if extra:
            b['distance']+=(b.electricity_base-a.electricity_base).abs()/15+(b.dtp3_base-a.dtp3_base).abs()/15
        b=b.sort_values(['distance','code']).iloc[0]
        used.add(b.code)
        row={'rise_code':a.code,'stall_code':b.code,'rise_year':int(a.year),'stall_year':int(b.year),'distance':b.distance}
        for k in measures:
            for suf in ('base','change','pre','post'):
                row['rise_'+k+'_'+suf]=a[k+'_'+suf];row['stall_'+k+'_'+suf]=b[k+'_'+suf]
        rows.append(row)
    out=pd.DataFrame(rows)
    out.to_csv(HERE/('pairs_strict.csv' if extra else 'pairs_school_year.csv'),index=False)
    summary={}
    for k in measures:
        for suf in ('base','change','pre','post'):
            a=out['rise_'+k+'_'+suf];b=out['stall_'+k+'_'+suf];ok=a.notna()&b.notna()
            summary[k+'_'+suf]={'pairs':int(ok.sum()),'rise_median':float(a[ok].median()) if ok.any() else None,'stall_median':float(b[ok].median()) if ok.any() else None,'median_paired_difference':float((a[ok]-b[ok]).median()) if ok.any() else None}
    prepost={}
    for k in ('u5mr','fertility','wage_emp','emp_agri','gdppc','urban','flfp'):
        cols=[f'{group}_{k}_{suf}' for group in ('rise','stall') for suf in ('pre','post')]
        x=out[cols].dropna()
        delta=(x[cols[1]]-x[cols[0]])-(x[cols[3]]-x[cols[2]])
        prepost[k]={'pairs':len(x),'rise_median_pre':float(x[cols[0]].median()) if len(x) else None,
                    'rise_median_post':float(x[cols[1]].median()) if len(x) else None,
                    'stall_median_pre':float(x[cols[2]].median()) if len(x) else None,
                    'stall_median_post':float(x[cols[3]].median()) if len(x) else None,
                    'median_paired_difference_in_change':float(delta.median()) if len(x) else None}
    return {'pairs':len(out),'measures':summary,'matched_prepost':prepost}

inputs=[ARCH/'meta.json',DTP]+[ARCH/(('gdppc_log' if k=='gdppc' else k)+'.json') for k in measures if k!='dtp3']
output={'common_windows':len(d),'common_countries':int(d.code.nunique()),'eligible_rise_countries':int((v.category=='rise').sum()),'eligible_stall_countries':int((v.category=='stall').sum()),'school_year':match(),'school_year_electricity_dtp':match(True),'input_sha256':{str(p):hashlib.sha256(p.read_bytes()).hexdigest() for p in inputs}}
(HERE/'results.json').write_text(json.dumps(output,indent=2)+'\n')
print(json.dumps(output,indent=2))
