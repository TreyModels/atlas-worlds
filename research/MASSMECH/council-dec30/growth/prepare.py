"""Extract the price and perimeter checks from an existing EFW 2024 archive."""
import os
for k in ('VECLIB_MAXIMUM_THREADS','OPENBLAS_NUM_THREADS','OMP_NUM_THREADS','NUMEXPR_NUM_THREADS','MKL_NUM_THREADS'):
    os.environ[k]='1'
from io import BytesIO
from pathlib import Path
from zipfile import ZipFile
from hashlib import sha256
import argparse
import pandas as pd
import numpy as np

ROOT=Path(__file__).resolve().parent
ZIP_HASH='19176a7c67a441fa8b1500dbfcd6c96fce48f8da70186101cfc3bed15928e93c'
PANEL_HASH='d86e033ea5b5a36e6328a14777f5a6376f562f03257e76d0997ec6ca7a6e359f'
PLAN_HASH='eab3be48d2c1a19b9902957c6ba93419da6f9493a3f0e4099cdd3dc8f072d8c9'
PANEL=ROOT.parents[1]/'trajectories/data/panel.csv.gz'
SOURCE=ROOT.parent/'aid_sources/sources/efw.zip'
def checked(file,digest):
    b=file.read_bytes()
    if sha256(b).hexdigest()!=digest:
        raise ValueError('Source hash mismatch for '+file.name)
    return b

def prepare(archive,panel,target):
    checked(ROOT/'PLAN.md',PLAN_HASH)
    codes=set(pd.read_csv(BytesIO(checked(panel,PANEL_HASH)),compression='gzip',usecols=['code']).code)
    assert len(codes)==217
    cols=['iso3','year','b_total_expend','b_total_expend_foreign','b_educ','b_educ_foreign',
          'deflator_wdi','gdp_current_lcu_wdi','gdp_constant_lcu_wdi','NGDP_D','exchrate_wdi','b_subnat_spend_educ']
    with ZipFile(BytesIO(checked(archive,ZIP_HASH))) as z:
        d=pd.read_stata(BytesIO(z.read('EFW2024_1021/efwdatabase_full.dta')),columns=cols,
                        convert_categoricals=False).rename(columns={'iso3':'code'})
    d=d[d.code.isin(codes)&d.year.between(2009,2022)].sort_values(['code','year'])
    d.year=d.year.astype(int)
    assert not d.duplicated(['code','year']).any()
    g,h,e,f=[d[x] for x in cols[2:6]]
    use=((g>0)&(h>=0)&(h<=g)&(e>0)&(f>=0)&(f<=e)&(e<=g*1.000001)
         &(f<=h*1.000001)&(e-f<=(g-h)*1.000001))
    d=d.loc[use].copy()
    assert len(d)==524 and d.code.nunique()==52
    audit=ROOT.parent/'accounts/audit.csv'
    if not audit.is_file():
        audit=ROOT.parent/'first-round/accounts/audit.csv'
    if audit.is_file():
        a=pd.read_csv(audit).query('nested').sort_values(['code','year'])
        assert list(zip(a.code,a.year))==list(zip(d.code,d.year))
        np.testing.assert_allclose(a[cols[2:6]],d[cols[2:6]],rtol=1e-10,atol=0)
    d.to_csv(target,index=False,float_format='%.17g')

if __name__=='__main__':
    arg=argparse.ArgumentParser()
    arg.add_argument('--zip',type=Path,default=SOURCE)
    arg.add_argument('--panel',type=Path,default=PANEL)
    arg.add_argument('--output',type=Path,default=ROOT/'input.csv')
    args=arg.parse_args()
    prepare(args.zip,args.panel,args.output)
