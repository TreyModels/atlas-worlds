"""Compare girls' and boys' absolute completion gaps around the 2000 commitments."""
from pathlib import Path
import sys
from analysis import extract, save
import pandas as pd

archive=Path(sys.argv[1])/'comparative-transitions-dec26/sdg202611.zip'
p=extract(archive,'SDG_DATA_NATIONAL.csv',[f'CR.MOD.{i}.{sex}' for i in (1,2,3) for sex in ('M','F')])
rows=[]
for i in (1,2,3):
    gap=(p[f'CR.MOD.{i}.M']-p[f'CR.MOD.{i}.F']).abs()
    for date in (2000,2015):
        q=gap.reindex(columns=[date-5,date,date+5]).dropna()
        pre=(q[date-5]-q[date])/5
        post=(q[date]-q[date+5])/5
        rows.append(dict(stage=i,year=date,n=len(q),pre_gap=q[date-5].mean(),at_goal_gap=q[date].mean(),
                         after_gap=q[date+5].mean(),annual_narrowing_pre=pre.mean(),
                         annual_narrowing_post=post.mean(),acceleration=(post-pre).mean()))
save(rows,'gender_gaps.csv')
