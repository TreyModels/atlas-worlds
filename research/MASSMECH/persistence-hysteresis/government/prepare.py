"""Build common government accounts and fiscal inputs from frozen public data."""
from pathlib import Path
from zipfile import ZipFile
from hashlib import sha256
import sys
import pandas as pd
import numpy as np
out=Path(__file__).resolve().parent
def verify(p,d):
    assert sha256(p.read_bytes()).hexdigest()==d, "Input hash mismatch for "+p.name
    return p
root=Path(sys.argv[1]) # repository root
op=verify(Path(sys.argv[2]),'7e35482e817d63b0cf638fb695f8a9fd2df9139ae830c0d13f2eba4706d50eca')
keys=['code','year']
p=pd.read_csv(verify(root/'research/overnight-research-2026-12-23/spending-growth-dec26/panel.csv.gz','d1a7d0cfe443e09598cf34f877d57927286508e6bec5a254aeb35ed9edaa7309')).set_index(keys)
w=pd.read_csv(verify(root/'research/MASSMECH/surplus-motor/fiscal/annual.csv.gz','7d2f8abca0cca962cb52d999cf40136e2d3a49c2a4f22556096837309ecb13b2')).set_index(keys)
levels={'primary':'1','secondary':'2T3','tertiary':'5T8','all':''}
def expenditure(s):
    return 'X.PPPCONST.'+ (s+'.' if s else '') +'FSGOV'
ids=[expenditure(s) for s in levels.values()]+['SAP.'+s for s in levels.values() if s]
with ZipFile(op) as z:
    r=pd.read_csv(z.open('OPRI_DATA_NATIONAL.csv'),usecols=['INDICATOR_ID','COUNTRY_ID','YEAR','VALUE','MAGNITUDE','QUALIFIER'],chunksize=300000,dtype={'INDICATOR_ID':str},keep_default_na=False)
    f=pd.concat(part.loc[part.INDICATOR_ID.isin(ids)] for part in r)
f['VALUE']=pd.to_numeric(f.VALUE,errors='coerce')
f=f[f.YEAR.between(1980,2024)].rename(columns={'COUNTRY_ID':'code','YEAR':'year'}).set_index(keys)
assert set(f.MAGNITUDE.unique()) <= {'','NIL'}
assert set(f.QUALIFIER.unique()) <= {'','NAT_EST','UIS_EST'}
f=f[(f.MAGNITUDE=='')&(f.VALUE>0)]
def get(k,x,y):
    return f.loc[f.INDICATOR_ID==k,['VALUE','QUALIFIER']].rename(columns={'VALUE':x,'QUALIFIER':y})
records=[]
for stage,s in levels.items():
    a=p[['population','income',stage]].join(get(expenditure(s),'real_total','flag'),how='outer')
    a['real_total']*=1e6
    a['stage']=stage
    a=a.join(get('SAP.'+s,'age','age_flag'),how='outer') if s else a.assign(age=np.nan,age_flag='')
    a['stage']=stage
    a['population']=a.population.where(a.population>0)
    b=a[a.population.notna()&a.real_total.notna()]
    np.testing.assert_allclose(b.real_total/b.population,b[stage],rtol=2e-8,atol=0)
    records.append(a.drop(columns=stage).join(w[['tax_share']]).reset_index())
g=pd.concat(records).sort_values(keys+['stage'])
assert not g.duplicated(keys+['stage']).any()
g=g[g[['population','income','real_total','age','tax_share']].notna().any(axis=1)]
g[g.stage!='all'][keys+['stage','real_total','population','age','flag']].to_csv(out/'spending.csv',index=False,float_format='%.14g')
g.to_csv(out/'fiscal_inputs.csv',index=False,float_format='%.14g')
print(g.groupby('stage')[['population','income','real_total','age','tax_share']].count())
