"""Extract public national aggregates from a WDI snapshot and the two council finance studies."""
import os
for key in ('OPENBLAS_NUM_THREADS','VECLIB_MAXIMUM_THREADS','MKL_NUM_THREADS','NUMEXPR_NUM_THREADS','OMP_NUM_THREADS','BLIS_NUM_THREADS'):
    os.environ[key]='1'
from pathlib import Path
import json, hashlib, gzip, argparse
import pandas as pd
D=Path(__file__).resolve().parent
URL='https://api.worldbank.org/v2/country/all/indicator/NE.CON.PRVT.PC.KD?format=json&date=1998:2024&per_page=15000&source=2'
PLAN='f0ab76a1bdfba982dd9d314bc2ab59785831e6c78b306eb91185d4367e8a7ac8'
PANEL='d86e033ea5b5a36e6328a14777f5a6376f562f03257e76d0997ec6ca7a6e359f'
def default_panel():
    for parent in [D,*D.parents[:4]]:
        candidate=parent/'trajectories/data/panel.csv.gz'
        if candidate.is_file(): return candidate
    return D/'data/panel.csv.gz'
def check(file,digest):
    if hashlib.sha256(file.read_bytes()).hexdigest()!=digest:
        raise ValueError('Vintage mismatch in '+file.name)
def extract(src,panel,aid,boost,dest):
    check(D/'PLAN.md',PLAN)
    check(src,'4a41d480510d3ed099204a8197c936287119599e45d20d372ea620d21b0520fa')
    check(panel,PANEL)
    check(aid,'fcf43e90b9ea75ff8a3bc221c7fd7eb2714e91b114881edeaf1b91c544434ba4')
    check(boost,'b444869c6d0f9ad64baeb001dcd60d433c07c90ca10b70a17d7b191fc602e499')
    head,raw=json.loads(src.read_bytes())
    assert head['pages']==1 and len(raw)==head['total'] and head['sourceid']=='2'
    assert all(x['indicator']['id']=='NE.CON.PRVT.PC.KD' for x in raw)
    codes=set(pd.read_csv(panel,usecols=['code']).code)
    c=pd.DataFrame([(r['countryiso3code'],int(r['date']),r['value']) for r in raw],columns=['code','year','cons_pc']).sort_values(['code','year'])
    c=c[c.code.isin(codes)].reset_index(drop=True)
    assert len(c)==5859 and not c.duplicated(['code','year']).any() and c.groupby('code').year.diff().dropna().eq(1).all()
    assert c.cons_pc.dropna().gt(0).all()
    a=pd.read_csv(aid,dtype=str)
    a=a[(a.DONOR=='ALLD')&(a.SECTOR=='110')&(a.MEASURE=='100')&(a.FLOW_TYPE=='D')&(a.MODALITY=='_T')].copy()
    assert (a.BASE_PER=='2024').all() and (a.UNIT_MULT=='6').all() and (a.UNIT_MEASURE=='USD').all()
    a['year']=a.year.astype(int)
    b=pd.read_csv(boost,usecols=['code','year','b_educ','deflator_wdi'])
    b=b[(b.code!='STP')&(b.b_educ>0)&(b.deflator_wdi>0)]
    z=c[['code','year']].merge(a[['code','year','usd_million_2024']],on=['code','year'],how='left',validate='1:1')
    z=z.merge(b,on=['code','year'],how='left',validate='1:1')
    dest.mkdir(parents=True,exist_ok=True)
    for name,x in [('consumption',c),('finance',z)]:
        (dest/(name+'.csv.gz')).write_bytes(gzip.compress(x.to_csv(index=False).encode(),mtime=0))
    print(head['lastupdated'],c.cons_pc.count(),z.usd_million_2024.count(),z.b_educ.count())
if __name__=='__main__':
    parser=argparse.ArgumentParser(description=URL)
    parser.add_argument('wdi',type=Path)
    parser.add_argument('--panel',type=Path,default=default_panel())
    parser.add_argument('--crs',type=Path,default=D.parent/'aid_sources/crs.csv')
    parser.add_argument('--boost',type=Path,default=D.parent/'growth/input.csv')
    parser.add_argument('--out',type=Path,default=D/'data')
    p=parser.parse_args()
    extract(p.wdi,p.panel,p.crs,p.boost,p.out)
