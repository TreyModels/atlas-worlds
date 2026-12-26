"""Reuse the survey-only completion draws for the manuscript's target-date comparisons."""
from pathlib import Path
import numpy as np
import pandas as pd

out=Path(__file__).resolve().parent
rows=[]
for stage in ['CR.1','CR.2','CR.3']:
    f=np.load(out/'draws'/f'{stage}-chart.npz')
    yrs=f['years'];vals=f['values'].astype(float);obs=f['reported']
    for goal in [2000,2015]:
        for width in [4,7]:
            for scope,dates in [('goal',[goal]),('shared_sample_neighbours',list(range(goal-2,goal+3)))]:
                for gap in [0,5,10,35]:
                    needed=sorted({v for y in dates for v in [y-width,y,y+width]})
                    if not set(needed)<=set(yrs):continue
                    use=np.ones(len(vals),dtype=bool)
                    for y in needed:
                        j=int(y-yrs[0]);use &= np.isfinite(vals[:,j,0])
                        for i in np.flatnonzero(use & ~obs[:,j]):
                            anchors=yrs[obs[i]]
                            use[i]=anchors[anchors>y].min()-anchors[anchors<y].max()<=gap
                    for date in dates:
                        ids=np.array([date-width,date,date+width])-yrs[0]
                        accelerations=np.diff(vals[use][:,ids],n=2,axis=1)[:,0,:]/width
                        stats=accelerations.mean(axis=0) if any(use) else np.full(vals.shape[-1],np.nan)
                        low,high=np.quantile(stats,[.025,.975])
                        rows.append(dict(stage=stage,goal=goal,nearby_date=date,width=width,scope=scope,maxgap=gap,
                                         systems=sum(use),mean_acceleration=stats.mean(),draw_low=low,draw_high=high))
pd.DataFrame(rows).to_csv(out/'goals_mi.csv',index=False,float_format='%.9g')
