from pathlib import Path
import pandas as pd
import zipfile,hashlib
out = Path(__file__).resolve().parent
z = Path.home()/'overnight-research-local/astra-inputs/OPRI-202602.zip'
assert hashlib.sha256(z.read_bytes()).hexdigest()=='7e35482e817d63b0cf638fb695f8a9fd2df9139ae830c0d13f2eba4706d50eca'
keys = [k+'.'+str(j)+sex+'.CP' for k in ['NERT','OFST'] for j in [1,2,3] for sex in ['','.F','.M']]
keys += ['SAP.'+str(j)+sex for j in [1,2,3] for sex in ['','.F','.M']]
keys += ['20062','20064','20070','20063','20065','20071']
with zipfile.ZipFile(z) as f:
    reader = pd.read_csv(f.open('OPRI_DATA_NATIONAL.csv'),chunksize=200000,low_memory=False,dtype={'INDICATOR_ID':str})
    d = pd.concat([a[a.INDICATOR_ID.isin(keys)] for a in reader])
d = d.query('1998<=YEAR<=2024').rename(columns={'COUNTRY_ID':'code','YEAR':'year','INDICATOR_ID':'item','VALUE':'value'})
d['flag'] = (d.MAGNITUDE.fillna('')+d.QUALIFIER.fillna('')).str.strip()
print(d.groupby('item').agg(rows=('value','count'),clean=('flag',lambda x:x.eq('').sum()),countries=('code','nunique')))
d[['code','year','item','value','flag']].sort_values(['code','year','item']).to_csv(out/'source.csv.gz',compression={'method':'gzip','mtime':0},index=False)
p = d.pivot(index=['code','year'],columns='item',values='value')
w = pd.read_csv('did-dec31/pause_windows.csv')
for j,k in enumerate(['primary','lower','upper'],1):
    v = w.query('stage==@k and treated').set_index(['code','t'])
    for h in [0,3,-3,-6]:
        ix = pd.MultiIndex.from_arrays([v.index.get_level_values(0),v.index.get_level_values(1)+h])
        v['net'+str(h)] = p['NERT.'+str(j)+'.CP'].reindex(ix).set_axis(v.index)
    print(k,len(v),v[['net0','net3']].dropna().shape,v[['net0','net3','net-3']].dropna().shape,v[['net0','net3','net-3','net-6']].dropna().shape)
