"""Revisit Ozier's older-male cutoff labour outcomes with score-clustered uncertainty."""
import argparse
from pathlib import Path
from zipfile import ZipFile

import numpy as np
import pandas as pd
from scipy.stats import t

parser=argparse.ArgumentParser(description=__doc__)
parser.add_argument('archive',type=Path)
args=parser.parse_args()
with ZipFile(args.archive) as archive, archive.open('ozier2018JHRv1_1/dta/ozier_jhr_rep_data_v1_1.dta') as f:
    data=pd.read_stata(f,convert_categoricals=False)
rows=[]
for band in [0.8,0.6,0.4]:
    sample=data[data.female.eq(0)&data.psdp_std98.gt(5)&data.rkcpe.astype(float).abs().lt(band)]
    for outcome in ['employed','self_employed']:
        d=sample[['passrkcpe','rkcpe','int_pass_rkcpe','finishsecondary',outcome]].dropna()
        x=np.column_stack([np.ones(len(d)),d[['passrkcpe','rkcpe','int_pass_rkcpe']]]).astype(float)
        y=d[['finishsecondary',outcome]].to_numpy(float)
        b=np.linalg.lstsq(x,y,rcond=None)[0]
        influence=(x@np.linalg.inv(x.T@x)[:,1])[:,None]*(y-x@b)
        scores=pd.DataFrame(influence).groupby(d.rkcpe.to_numpy()).sum().to_numpy()
        g,n=len(scores),len(d)
        vcov=scores.T@scores*(g/(g-1))*((n-1)/(n-x.shape[1]))
        first,reduced=b[1]
        for name,value,v in [('completion_jump',first,[1,0]),('job_jump',reduced,[0,1]),
                             ('wald_per_completion',reduced/first,[-reduced/first**2,1/first])]:
            v=np.array(v)
            half=t.ppf(.975,g-1)*np.sqrt(v@vcov@v)
            rows.append(dict(bandwidth_points=int(band*100),outcome=outcome,estimand=name,n=n,
                             score_clusters=g,pp=100*value,low=100*(value-half),high=100*(value+half)))
pd.DataFrame(rows).to_csv(Path(__file__).with_name('kenya_jobs.csv'),index=False,float_format='%.4f')
