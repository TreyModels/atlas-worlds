"""WIDE lower secondary among primary completers 15–24. Match labour
changes ending at/before the first survey and starting at/after the second.
Choose the nearest interval of 2–5 years, permitting at most two years
between the survey and adjacent labour endpoint. No source switching.
"""
from pathlib import Path
import pandas as pd
import numpy as np
w=pd.read_csv(Path.home()/'overnight-research-local/upper-secondary-mechanisms-dec26/wide_apr2026.csv',encoding='latin1',usecols=['iso_code','year','survey','category','comp_prim_1524_m','comp_lowsec_1524_m','comp_prim_1524_no','comp_lowsec_1524_no'])
w=w.query("category=='Total' and comp_prim_1524_no>=250 and comp_prim_1524_no==comp_lowsec_1524_no and comp_prim_1524_m>0 and comp_lowsec_1524_m<=comp_prim_1524_m").copy()
w['conditional']=100*w.comp_lowsec_1524_m/w.comp_prim_1524_m
d=pd.read_csv('../labour/labour_panel.csv')
d=d[d.paid_1.between(0,100)].copy()
d['note']=d.employeenote_1.str.cat(d.popnote_1,sep=';')
q=d.merge(d,on=['iso','source','note'],suffixes=('0','1'))
q=q[(q.year1-q.year0).between(2,5)]
q['cost']=(q.paid_10-q.paid_11)/(q.year1-q.year0)
rows=[]
for (iso,programme),g in w.groupby(['iso_code','survey']):
    if iso not in q.iso.values:continue
    g=g.sort_values('year')
    for a,b in zip(g.itertuples(),list(g.itertuples())[1:]):
        if b.year-a.year<2 or (iso=='NPL' and b.year==2025):continue
        u=q[(q.iso==iso)&q.year1.between(a.year-2,a.year)]
        v=q[(q.iso==iso)&q.year0.between(b.year,b.year+2)]
        pairs=u.merge(v,on=['iso','source','note'],suffixes=('_earlier','_later'))
        if not len(pairs):continue
        x=pairs.assign(distance=a.year-pairs.year1_earlier+pairs.year0_later-b.year,span=(pairs.year1_earlier-pairs.year0_earlier-3).abs()+(pairs.year1_later-pairs.year0_later-3).abs()).sort_values(['distance','span','source']).iloc[0]
        rows.append(dict(iso=iso,programme=programme,first=a.year,last=b.year,earlier=x.cost_earlier,school=(b.conditional-a.conditional)/(b.year-a.year),later=x.cost_later))
f=pd.DataFrame(rows)
print(f.round(2).to_string(index=False))
f.to_csv('continuation_windows.csv',index=False)
