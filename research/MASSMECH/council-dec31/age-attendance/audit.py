"""Audit the largest divergences between the level and the age group."""
from pathlib import Path
from zipfile import ZipFile
import pandas as pd
import numpy as np
import hashlib
out = Path(__file__).resolve().parent
src = Path.home()/'overnight-research-local/astra-inputs/OPRI-202602.zip'
assert hashlib.sha256(src.read_bytes()).hexdigest()=='7e35482e817d63b0cf638fb695f8a9fd2df9139ae830c0d13f2eba4706d50eca'
p = pd.read_csv(out/'histories.csv.gz').query("stage=='upper' and main and pause==1").copy()
annual = pd.read_csv(out/'source.csv.gz').pivot(index=['code','year'],columns='item',values='value')
annual['roll_change'] = 100*np.log(annual['20070']/annual.groupby(level=0)['20070'].shift())
annual['jump'] = annual.roll_change.abs().gt(100*np.log(1.25))
def at(k,h):
    return annual[k].reindex(pd.MultiIndex.from_arrays([p.country,p.t+h])).set_axis(p.index)
p['jump'] = pd.concat([at('jump',h) for h in [1,2,3]],axis=1).any(axis=1)
p['peak'] = pd.concat([at('roll_change',h) for h in [1,2,3]],axis=1).abs().max(axis=1)
p['ratio'] = p.after_gross-p.after_net
fields = ['after_roll_change','after_any_change','after_net','after_gross','after_balance','ratio','during_net','during_gross']
samples = {'all':p,'omit_jumps':p[~p.jump],'omit_two':p[~p.country.isin(['IRL','UZB'])],'unflagged':p[p.unflagged]}
samples['no_pandemic'] = p[p.t<2017]
rows = []
for name,q in samples.items():
    b = q.groupby('country')[fields].mean()
    rows.append(dict(sample=name,n=len(q),systems=len(b),**b.mean().to_dict()))
    if name=='all':
        for code in b.index:
            rows.append(dict(sample='leave_'+code,n=len(q[q.country!=code]),systems=len(b)-1,**b.drop(index=code).mean().to_dict()))
pd.DataFrame(rows).to_csv(out/'influence.csv',index=False)
print(pd.DataFrame(rows).iloc[:5].round(2).to_string(index=False))
print(p[p.jump][['country','t','peak','after_balance','ratio']].round(2).to_string(index=False))
p[['country','t','peak','jump']+fields].to_csv(out/'changes.csv',index=False)
with ZipFile(src) as z:
    table = []
    for m in pd.read_csv(z.open('OPRI_METADATA.csv'),chunksize=200000,dtype=str,keep_default_na=False):
        v = m[m.COUNTRY_ID.isin(['IRL','UZB']) & m.YEAR.isin(['2015','2016','2017','2018','2019','2020'])&m.INDICATOR_ID.isin(['20070','20064','NERT.3.CP','SAP.3'])]
        table.append(v)
    v = pd.concat(table)
    v.to_csv(out/'source-notes.csv',index=False)
    print(v[['COUNTRY_ID','TYPE','METADATA']].drop_duplicates().head(14).to_string(index=False)[:1000])
