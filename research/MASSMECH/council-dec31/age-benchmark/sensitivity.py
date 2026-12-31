"""Check donor concentration, influential histories and revised lower rates."""
from pathlib import Path
import pandas as pd
import numpy as np
from scipy.stats import t
import zipfile
out=Path(__file__).resolve().parent
pairs=pd.read_csv(out/'pairs.csv')
models=pd.read_csv(out/'model.csv')
matches=pd.read_csv(out/'matches.csv')
panel=pd.read_csv(out/'histories.csv.gz')
q=pairs.query("mode=='fit_full'").copy()
primary=matches.query("mode=='main' and stage=='upper'").copy()
paired=pairs.query("mode=='main'").copy()
def mean(g):
    return g.groupby('code')[['gain','pred','resid']].mean().mean()
def summarize(z,tag):
    g=z.groupby('code').resid.mean()
    ci=t.ppf(.975,len(g)-1)*g.sem()
    return dict(sample=tag,n=len(g),windows=len(z),**mean(z).to_dict(),lo=g.mean()-ci,hi=g.mean()+ci)
results=[]
for group,df in [('direct',primary),('paired',paired)]:
    names=['ctrl_code'] if group=='direct' else ['ctrl_code_U','ctrl_code_L']
    ds=np.unique(df[names].to_numpy())
    outlier=[]
    for donor in ds:
        z=df[~df[names].eq(donor).any(axis=1)]
        outlier.append(dict(group=group,donor=donor,**summarize(z,'without donor')))
    results.extend(outlier)
    print(group, 'donor omitted range', min(x['resid'] for x in outlier),max(x['resid'] for x in outlier))
for name,z in [('all',q),('no AZE',q[q.code!='AZE']),('no CPV',q[q.code!='CPV']),('no AZE/CPV',q[~q.code.isin(['AZE','CPV'])]),('no extreme 10pp change',q[(q.gain_U.abs()<=10)&(q.gain_L.abs()<=10)])]:
    results.append(summarize(z,name))
    print(name,mean(z).round(2).to_dict())
for name,z in [('all',q),('no AZE/CPV',q[~q.code.isin(['AZE','CPV'])])]:
    m=z.groupby('code')[['gain_U','gain_L','pred_U','pred_L','resid_U','resid_L']].mean().mean()
    print(name,m.round(2).to_dict())
pd.DataFrame(results).to_csv(out/'sensitivity.csv',index=False)
raw=Path.home()/'overnight-research-local/entry-validation/opri-tail'
items=['NERT.2.CP','OFST.2.CP','SAP.2','20064','999975','999976','NERT.3.CP','OFST.3.CP','SAP.3','999977','999978']
with zipfile.ZipFile(raw) as z:
    data=[]
    for m in pd.read_csv(z.open('OPRI_DATA_NATIONAL.csv'),chunksize=200000,dtype=str,keep_default_na=False):
        data.append(m[m.INDICATOR_ID.isin(items)&m.COUNTRY_ID.isin(q.code)])
    a=pd.concat(data)
    v=a.assign(VALUE=pd.to_numeric(a.VALUE),YEAR=a.YEAR.astype(int)).pivot(index=['COUNTRY_ID','YEAR'],columns='INDICATOR_ID',values='VALUE')
    v.to_csv(out/'november.csv')
for j,k in [(2,'L'),(3,'U')]:
    net=v[f'NERT.{j}.CP']
    valid=net.between(0,100)&(net+100*v[f'OFST.{j}.CP']/v[f'SAP.{j}']-100).abs().le(.01)
    n=net.where(valid)
    def at(ser,lag):
        return ser.reindex(pd.MultiIndex.from_arrays([q.code,q.t+lag])).to_numpy()
    q[f'Nov_{k}']=at(n,3)-at(n,0)
    q[f'stable_{k}']=True
    for key in ['999975','999976'] if j==2 else ['999977','999978']:
        for lag in range(-6,4):
            q[f'stable_{k}'] &= (at(v[key],lag)==at(v[key],0))
q['Nov_gap']=q.Nov_U-q.Nov_L
q.to_csv(out/'vintage.csv',index=False)
print(q.query("code in ['AZE','MRT','CPV']")[['code','t','gain_U','gain_L','Nov_U','Nov_L']].round(2).to_string(index=False))
z=q[q.stable_L&q.stable_U].dropna(subset=['Nov_U','Nov_L'])
print(len(z),z.code.nunique(),z.groupby('code')[['gain_U','gain_L','gain','Nov_U','Nov_L','Nov_gap']].mean().mean().round(2).to_dict())
