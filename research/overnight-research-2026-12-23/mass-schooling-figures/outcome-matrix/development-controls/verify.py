from pathlib import Path
import numpy as np
import pandas as pd
here=Path(__file__).resolve().parent
d=pd.read_csv(here/'estimates.csv')
w=pd.read_csv(here/'windows.csv.gz')
for keys,g in d.groupby(['stage','source','scope','h']):
    assert len(g)==6 and g.systems.nunique()==g.windows.nunique()==1
for _,g in w[w.scope=='all horizons'].groupby(['stage','source']):
    assert (g.groupby(['code','start']).h.nunique()==3).all()
ref=pd.read_csv(here.parent/'eci_only.csv')
for row in d.query('model=="baseline" and scope=="per horizon"').itertuples():
    stage='GER.5T8' if row.stage=='tertiary GER' else row.stage
    early,late=('eci_sitc',stage) if row.direction=='ECI first' else (stage,'eci_sitc')
    source='unflagged' if row.source=='source' else row.source
    old=ref[(ref.gap==row.h-5)&(ref.early==early)&(ref.late==late)&(ref['sample']==source)].iloc[0]
    if row.windows==old.windows:
        assert np.isclose(row.r,old.r,equal_nan=True,atol=1e-6)
