"""Within-country levels and changes across surveys of the same programme."""
import re
import numpy as np
import pandas as pd
from transitions import OUT

same=pd.read_csv(OUT/'same_survey_three_levels.csv')
v=same.pivot(index=['COUNTRY_ID','YEAR','source'],columns='level',values=['richest','poorest','national'])
gap=v.richest-v.poorest
gap['upper_minus_primary']=gap['CR.3']-gap['CR.1']
gap.to_csv(OUT/'within_survey_gaps.csv')
# Read the source-matched national/quintile estimates constructed in completion.py.
w=pd.read_csv(OUT/'wealth_survey_observations.csv')
w['program']=w.source.str.extract(r'\b(DHS|MICS)\b',flags=re.I)[0].str.upper()
w=w.dropna(subset=['program'])
rows=[]
for (code,level),g in w.groupby(['COUNTRY_ID','level']):
    for new in g.sort_values('YEAR',ascending=False).itertuples():
        if not 2010<=new.YEAR<=2024:continue
        possible=g[(g.program==new.program)&(g.YEAR.between(new.YEAR-15,new.YEAR-5))&(g.source!=new.source)]
        if possible.empty:continue
        old=possible.sort_values('YEAR').iloc[0]
        row=dict(code=code,level=level,programme=new.program,start=int(old.YEAR),end=new.YEAR,
                 start_source=old.source,end_source=new.source)
        for name in ['national','poorest','richest']:
            row[name+'_base']=old[name]
            row[name+'_end']=getattr(new,name)
            row[name+'_annual_change']=(getattr(new,name)-old[name])/(new.YEAR-old.YEAR)
        row['poorest_minus_richest_gain']=row['poorest_annual_change']-row['richest_annual_change']
        rows.append(row)
        break
d=pd.DataFrame(rows)
d.to_csv(OUT/'repeat_surveys.csv',index=False)
res=[]
for level,g in d.groupby('level'):
    for band,h in [('all',g),('below_50',g[g.national_base<50]),('50_to_below_90',g[g.national_base.between(50,90,inclusive='left')]),
                   ('90_plus',g[g.national_base>=90])]:
        res.append(dict(level=level,starting_completion=band,countries=len(h),
          poorest_gain_median=h.poorest_annual_change.median(),richest_gain_median=h.richest_annual_change.median(),
          paired_difference_median=h.poorest_minus_richest_gain.median(),gap_narrowed=(h.poorest_minus_richest_gain>0).sum(),
          poorest_gained_and_gap_narrowed=((h.poorest_minus_richest_gain>0)&(h.poorest_annual_change>0)).sum()))
pd.DataFrame(res).to_csv(OUT/'repeat_summary.csv',index=False)

# Show how much the empirical pattern depends on floor and ceiling arithmetic.
sensitivity=[]
for level,g in d.groupby('level'):
    for band,mask in [('below_50',g.national_base<50),('50_to_below_90',g.national_base.between(50,90,inclusive='left'))]:
        for label,floor,ceiling in [('all',0,100.001),('both_5_to_95',5,95)]:
            h=g[mask & g.poorest_base.between(floor,ceiling) & g.richest_base.between(floor,ceiling)]
            sensitivity.append(dict(level=level,band=band,restriction=label,countries=len(h),
                narrowed=(h.poorest_minus_richest_gain>0).sum(),gap_change_median=h.poorest_minus_richest_gain.median()))
pd.DataFrame(sensitivity).to_csv(OUT/'wealth_floor_ceiling.csv',index=False)
