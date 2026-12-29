"""Select already public aggregate estimates from the prior DHS release."""
from pathlib import Path
import hashlib
import sys
import pandas as pd
from itertools import product

HERE=Path(__file__).resolve().parent
prior=Path(sys.argv[1])
for row in (HERE/'source.sha256').read_text().splitlines():
    sha,f=row.split()
    assert hashlib.sha256((prior/f).read_bytes()).hexdigest()==sha
d=pd.read_csv(prior/'surveys.csv',dtype={'survey':str})
info=pd.read_csv(prior/'inventory.csv',dtype={'survey':str}).fillna('')
om=pd.read_csv(prior/'omissions.csv',dtype={'survey':str})
stages=[]
excluded=[]
for (iso,survey,age),r in d.groupby(['iso3','survey','age']):
    frame=r.set_index('metric')
    for lo,hi in [('primary','secondary'),('secondary','higher')]:
        metrics=[lo,hi,hi+'_given_'+lo]
        meta=dict(iso3=iso,country=r.country.iloc[0],age=age,route=lo+'_'+hi,survey=survey,year=r.year.iloc[0])
        absent=[m for m in metrics if m not in frame.index]
        if absent:
            reasons=om.loc[(om.iso3==iso)&(om.survey==survey)&(om.age==age)&om.metric.isin(absent),'reason'].unique()
            excluded.append(dict(meta,reason=' | '.join(reasons),unavailable=' '.join(absent)))
            continue
        rec=dict(meta,df=int(frame.loc[lo,'df']))
        for name,metric in zip(['p','y','q'],metrics):
            x=frame.loc[metric]
            for col in ('top','bottom','gap','se_top','se_bottom','se','n_top','n_bottom'):
                rec[name+'_'+col]=x[col]
            assert x.df==rec['df']
        for group in ('top','bottom'):
            assert abs(rec['p_'+group]*rec['q_'+group]/100-rec['y_'+group])<1.e-6
        stages.append(rec)
for row in info.itertuples():
    if row.status=='included':continue
    excluded.append(dict(iso3=row.iso3,country=row.country,age='both',route='both',survey=row.survey,
                         year=row.year,reason=row.reason or row.status,unavailable='all standard DHS comparisons'))
pd.DataFrame(stages).sort_values(['iso3','age','route','year']).to_csv(HERE/'inputs.csv',index=False)
pd.DataFrame(excluded).sort_values(['iso3','age','route','year']).to_csv(HERE/'missing.csv',index=False)
