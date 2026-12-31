"""Transcription of published Figure 2, Liu et al., doi:10.1016/j.actpsy.2026.106298.
The percentages are chart labels rounded to one decimal place. No counts are inferred.
"""
import pandas as pd
labels=[
    (2018,45.6,13.1,0.7,40.6),
    (2019,32.0,12.0,0.8,55.1),
    (2020,33.8,15.6,0.8,49.7),
    (2021,55.3,14.4,0.8,29.6),
    (2022,52.3,22.9,2.3,22.5),
    (2023,49.0,26.2,2.9,21.8),
    (2024,41.4,42.8,5.1,10.6)]
d=pd.DataFrame(labels,columns=['year','junior_or_below','bachelor','masters_plus','no_requirement'])
d['sum_displayed']=d.iloc[:,1:].sum(axis=1)
d['ba_plus_pct']=100*(d.bachelor+d.masters_plus)/d.sum_displayed
d['specified_pct']=100*(1-d.no_requirement/d.sum_displayed)
d['ba_given_specified_pct']=100*d.ba_plus_pct/d.specified_pct
d.to_csv('published-figure2.csv',index=False,float_format='%.4f')
a,b=d.iloc[0],d.iloc[-1]
specified=(b.specified_pct-a.specified_pct)*(a.ba_given_specified_pct+b.ba_given_specified_pct)/200
higher=(b.ba_given_specified_pct-a.ba_given_specified_pct)*(a.specified_pct+b.specified_pct)/200
assert abs(specified+higher-(b.ba_plus_pct-a.ba_plus_pct))<1e-8
print('Percentage point change from greater specification',specified)
print('Percentage point change from higher threshold conditional on specification',higher)
