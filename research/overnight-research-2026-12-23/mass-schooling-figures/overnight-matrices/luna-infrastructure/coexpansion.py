"""Count simultaneous rises, one latest five-year pair per observed system."""
from pathlib import Path
from zipfile import ZipFile
import numpy as np
import pandas as pd
from prepare import indicators
here=Path(__file__).resolve().parent
draws=here.parents[1]/'observed-audit/draws'
schools={}
for i in (1,2,3):
    ar=np.load(draws/f'CR.{i}-chart.npz')
    schools[f'CR.{i}']=pd.DataFrame(np.where(ar['reported'],ar['values'][:,:,0],np.nan),index=ar['codes'],columns=ar['years'])
edition=Path.home()/'overnight-research-local/comparative-transitions-dec26/sdg202611.zip'
roster=set.union(*(set(q.index) for q in schools.values()))
with ZipFile(edition) as z:
    chunks=pd.read_csv(z.open('SDG_DATA_NATIONAL.csv'),chunksize=200000,low_memory=False)
    tab=pd.concat([c[(c.INDICATOR_ID=='GER.5T8')&c.MAGNITUDE.isna()&c.QUALIFIER.isna()&c.COUNTRY_ID.isin(roster)] for c in chunks])
schools['GER.5T8']=tab.pivot(index='COUNTRY_ID',columns='YEAR',values='VALUE')
rows=[]
for metric,econ in indicators().items():
    for stage,school in schools.items():
        codes=school.index.intersection(econ.index)
        panels=[p.reindex(index=codes,columns=np.arange(1990,2025)).to_numpy(dtype=float) for p in [school,econ]]
        s,e=(p[:,5:]-p[:,:-5] for p in panels)
        for i,code in enumerate(codes):
            times=np.flatnonzero(np.isfinite(s[i])&np.isfinite(e[i]))
            if not len(times):continue
            t=times[-1]
            rows.append(dict(code=code,stage=stage,indicator=metric,start=1990+t,end=1995+t,
                             school_change=s[i,t],resource_change=e[i,t],school_rose=s[i,t]>0,resource_rose=e[i,t]>0,
                             resource_flat=e[i,t]==0,both_rose=(e[i,t]>0 and s[i,t]>0)))
d=pd.DataFrame(rows)
d.to_csv(here/'coexpansion_systems.csv.gz',index=False,compression={'method':'gzip','mtime':0})
d.groupby(['stage','indicator']).agg(systems=('code','nunique'),school_rose=('school_rose','sum'),
                                    resource_rose=('resource_rose','sum'),resource_flat=('resource_flat','sum'),
                                    both_rose=('both_rose','sum'),median_end=('end','median')).to_csv(here/'coexpansion.csv')
