"""Global cross-check for supply and demand proxies, with explicit window support."""
from pathlib import Path
from zipfile import ZipFile
import argparse
import numpy as np
import pandas as pd

out=Path(__file__).resolve().parent
codes=set(pd.read_csv(out.parent/'entry-validation/participation.csv').code)
cases=set(pd.read_csv(out/'matches.csv')['case'])
metrics={'20064':'lower','20070':'upper','20170':'teachers','SAP.2':'low_age','SAP.3':'up_age'}
parser=argparse.ArgumentParser(description=__doc__)
parser.add_argument('archive',nargs='?')
parser.add_argument('--skip-year',action='store_true',help='leave t+1 entirely unused')
args=parser.parse_args()
gap=2 if args.skip_year else 1
suffix='_skip_year' if args.skip_year else ''
if args.archive:
    with ZipFile(args.archive) as z,z.open('OPRI_DATA_NATIONAL.csv') as f:
        parts=[]
        for g in pd.read_csv(f,chunksize=200000,dtype={'INDICATOR_ID':str,'VALUE':str},keep_default_na=False):
            g=g[g.COUNTRY_ID.isin(codes)&g.INDICATOR_ID.isin(metrics)&g.YEAR.between(1998,2015)].copy()
            g['series']=g.INDICATOR_ID.map(metrics)
            parts.append(g)
        pd.concat(parts)[['COUNTRY_ID','YEAR','series','VALUE','QUALIFIER']].sort_values(['COUNTRY_ID','YEAR','series']).to_csv(out/'panel_cells.csv.gz',index=False,compression={'method':'gzip','mtime':0})
cells=pd.read_csv(out/'panel_cells.csv.gz',keep_default_na=False)
cells.VALUE=pd.to_numeric(cells.VALUE,errors='coerce')
cells=cells[cells.VALUE.gt(0)]
records=[]
for spec in ['published_endpoints','unflagged_endpoints','complete_unflagged']:
    dat=cells if spec=='published_endpoints' else cells[cells.QUALIFIER.eq('')|cells.series.isin(['low_age','up_age'])]
    for code,g in dat.groupby('COUNTRY_ID'):
        x=g.pivot(index='YEAR',columns='series',values='VALUE').reindex(index=range(1998,2016),columns=metrics.values())
        for t in range(2001,2013-gap):
            a=x.loc[t-3:t,['lower','teachers','low_age']]; b=x.loc[t+gap:t+gap+3,['upper','up_age']]
            if spec=='complete_unflagged' and (a.isna().any().any() or b.isna().any().any()):continue
            ratios=pd.concat([a.iloc[-1]/a.iloc[0],b.iloc[-1]/b.iloc[0]])
            if ratios.notna().all():
                records.append(dict(spec=spec,code=code,t=t,**np.log(ratios).to_dict()))
windows=pd.DataFrame(records)
windows.to_csv(out/f'panel_windows{suffix}.csv',index=False,float_format='%.10g')
est=[]
predictors=['lower','teachers','low_age','up_age']
for (spec,g) in windows.groupby('spec'):
    for pop in ['all','nine']:
        d=g if pop=='all' else g[g.code.isin(cases)]
        # Require within-system and within-year replication. Iteratively remove singletons.
        while len(d):
            keep=(d.groupby('code').code.transform('size')>1)&(d.groupby('t').t.transform('size')>1)
            if keep.all():break
            d=d[keep]
        n=len(d); nc=d.code.nunique()
        fx=pd.get_dummies(d[['code','t']].astype(str),drop_first=True,dtype=float)
        X=np.column_stack([d[predictors],np.ones(n),fx])
        k=np.linalg.matrix_rank(X) if n else 0
        if n<=k or k<X.shape[1]:
            est.append(dict(spec=spec,pop=pop,windows=n,systems=nc,reason='insufficient rank'));continue
        y=d.upper.to_numpy()
        beta=np.linalg.lstsq(X,y,rcond=None)[0]
        u=y-X@beta
        scores=pd.DataFrame(X*u[:,None]).groupby(d.code.to_numpy()).sum().to_numpy()
        bread=np.linalg.inv(X.T@X)
        var=bread@(scores.T@scores)@bread*(nc/(nc-1))*((n-1)/(n-k))
        for i,term in enumerate(predictors):
            est.append(dict(spec=spec,pop=pop,windows=n,systems=nc,term=term,coefficient=beta[i],
                         cluster_se=np.sqrt(max(0,var[i,i])) if nc>=20 else None,
                         pct_for_10pc=100*np.expm1(np.log(1.1)*beta[i])))
pd.DataFrame(est).to_csv(out/f'panel_results{suffix}.csv',index=False,float_format='%.9g')
