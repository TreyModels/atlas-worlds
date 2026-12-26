"""Check preserved anchors, missing boundaries, uncertainty and archive contents."""
from pathlib import Path
from zipfile import ZipFile
import argparse
import numpy as np
import pandas as pd
from impute import M
from pooling import pool

here=Path(__file__).resolve().parent
p=argparse.ArgumentParser();p.add_argument('scratch',type=Path);args=p.parse_args()
sd=args.scratch/'raw/comparative-transitions-dec26/sdg202611.zip'
with ZipFile(sd) as z,z.open('SDG_DATA_NATIONAL.csv') as f:
    parts=[]
    for d in pd.read_csv(f,usecols=['COUNTRY_ID','INDICATOR_ID','YEAR','VALUE'],chunksize=200000):
        parts.append(d[d.INDICATOR_ID.isin(['CR.1','CR.2','CR.3'])])
    schools=pd.concat(parts)
intake=pd.read_csv(args.scratch/'study/cross-level-dec26/annual_panel.csv.gz').pivot(index='code',columns='year',values='primary_intake')
tested=0
for name in (here/'draws').glob('*.npz'):
    f=np.load(name);a=f['values'];flags=f['reported'];years=f['years'];codes=f['codes']
    if name.stem=='primary-gross-intake':ref=intake
    else:
        stage=name.stem.split('-')[0]
        ref=schools[schools.INDICATOR_ID.eq(stage)].pivot(index='COUNTRY_ID',columns='YEAR',values='VALUE')
    orig=ref.reindex(index=codes,columns=years).to_numpy()
    assert a.shape==(len(codes),len(years),100)
    assert np.allclose(a[flags],orig[flags,None],atol=.0001)
    for i,mask in enumerate(flags):
        idx=np.flatnonzero(mask)
        assert np.isnan(a[i,:idx.min()]).all() and np.isnan(a[i,idx.max()+1:]).all()
        assert np.isfinite(a[i,idx.min():idx.max()+1]).all()
    tested+=1
assert tested==16
r=pd.read_csv(here/'mi_economic.csv')
assert len(r)==160 and r.r.between(-1,1).all() and (r.low<=r.r).all() and (r.high>=r.r).all()
for _,g in r[r.direction.eq('s_to_e')].groupby(['maxgap','shift']):
    g=g.sort_values('p')
    assert len(g)==16 and np.allclose(g.holm_16,np.minimum(1,np.maximum.accumulate(g.p.to_numpy()*np.arange(16,0,-1))))
    assert (g.holm_16>.05).all()
b=np.tile([1,2],M//2); pooled=pool(b,np.repeat(.4,M),25)
assert np.isclose(pooled[1]**2,.4+(1+1/M)*np.var(b,ddof=1))
for file in ['legacy_summaries.zip','paired_results.zip']:
    with ZipFile(here/file) as z:assert z.testzip() is None
a=pd.read_csv(here/'intake_mi.csv'); assert len(a)==4 and a.systems.tolist()==[99,108,111,113]
print('Verified 16 sets of 100 draws, observed values and both boundaries, Rubin variance, all Holm families, intake support and both archives.')
