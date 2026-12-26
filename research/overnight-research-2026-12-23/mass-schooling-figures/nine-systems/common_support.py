"""Measure how much the bound can see and compare completion on the same survey years."""
from pathlib import Path
import pandas as pd

out=Path(__file__).resolve().parent
s=pd.read_csv(out.parent/'entry-validation/systems.csv').set_index('code')
match=pd.read_csv(out/'matches.csv').query("design=='main' and rank==1")
cells=pd.read_csv(out/'source_cells.csv')
values=cells.pivot(index='year',columns=['code','series'],values='value')
rows=[]
for pair in match.itertuples():
    row=dict(case=pair.case,control=pair.control)
    both=values.reindex(columns=pd.MultiIndex.from_product([[pair.case,pair.control],['primary_survey','primary_model']]))
    # Calendar years 4 years after the nominal school-cohort year, on identical support.
    early=both.loc[2002:2006].dropna()
    late=both.loc[2015:2019].dropna()
    delta=late.mean()-early.mean()
    row['early_survey_years']=' '.join(map(str,early.index))
    row['late_survey_years']=' '.join(map(str,late.index))
    for source in ['primary_survey','primary_model']:
        row[source+'_contrast']=delta[pair.case,source]-delta[pair.control,source]
    for role in ('case','control'):
        a=s.loc[getattr(pair,role)]
        # Width of the earlier plausible entry-share interval before rounding.
        row[role+'_baseline_width_pp']=100*(a.L2005-a.U2005)/a.N2005
        row[role+'_upper_attainment_change_pp']=100*(a.U2020/a.N2020-a.U2005/a.N2005)
    rows.append(row)
pd.DataFrame(rows).to_csv(out/'support.csv',index=False,float_format='%.9g')
