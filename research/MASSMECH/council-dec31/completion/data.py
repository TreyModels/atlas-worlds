"""Construct completion survey and school exposure ledgers."""
from pathlib import Path
import pandas as pd
import numpy as np
from zipfile import ZipFile
import hashlib
out=Path(__file__).resolve().parent
root=Path.home()/'overnight-research-local'
sdg=root/'comparative-transitions-dec26/sdg202611.zip'
wide=root/'upper-secondary-mechanisms-dec26/wide_apr2026.csv'
assert hashlib.sha256(wide.read_bytes()).hexdigest()=='0743ca6887a7f4e2e70cb199b4e389e170257817bdca6635cd71c099b6e61798'
assert hashlib.sha256(sdg.read_bytes()).hexdigest()=='cb74bb6a8d81f4aed1a173732545954a1ddd09008dbd55a4a14a4036723b0fea'
c=pd.read_csv('matrix-dec31/completion.csv').query("stage in ['lower','upper'] and year>=2001")
assert not c.duplicated(['code','year','stage']).any()
with ZipFile(sdg) as z:
    source=[]
    for q in pd.read_csv(z.open('SDG_METADATA.csv'),chunksize=200000,dtype=str,keep_default_na=False):
        q=q[q.INDICATOR_ID.isin(['CR.2','CR.3'])&q.TYPE.eq('Source:Data sources')].copy()
        source.append(q)
m=pd.concat(source).rename(columns={'COUNTRY_ID':'code','YEAR':'year','METADATA':'source'})
m['year']=m.year.astype(int)
m['stage']=m.INDICATOR_ID.map({'CR.2':'lower','CR.3':'upper'})
m=m.groupby(['code','stage','year']).source.agg(' | '.join).reset_index()
c=c.merge(m,on=['code','stage','year'],how='left',validate='1:1')
c['program']=np.select([c.source.str.contains(x,case=False,na=False) for x in ['DHS','MICS','EU-LFS','LFS','ECLAC']],['DHS','MICS','EU-LFS','LFS','ECLAC'],default='other')
c.to_csv(out/'uis.csv',index=False)
w=pd.read_csv(wide,encoding='latin1',usecols=['iso_code','year','survey','category','comp_lowsec_v2_m','comp_lowsec_v2_no','comp_upsec_v2_m','comp_upsec_v2_no'])
w=w[w.category=='Total'].rename(columns={'iso_code':'code','survey':'program'}).copy()
w=w.dropna(subset=['year','code','program'])
w['year']=w.year.astype(int)
observations=[]
for level,key in [('lower','lowsec'),('upper','upsec')]:
    k='comp_'+key+'_v2'
    a=w[w[k+'_m'].between(0,1)&w[k+'_no'].ge(50)].copy()
    a['stage']=level
    a['reported']=100*a[k+'_m']
    a['n']=a[k+'_no']
    observations.append(a[['code','year','stage','program','reported','n']])
w=pd.concat(observations,ignore_index=True)
assert not w.duplicated(['stage','program','code','year']).any()
w=w.merge(c[['code','stage','year','reported','program','source']].rename(columns={'program':'uis_program','reported':'uis_reported'}),on=['code','stage','year'],how='left',validate='m:1')
w['shared']=w.program.eq(w.uis_program)
w.to_csv(out/'wide.csv',index=False)
print(w.groupby(['stage','shared']).size())
print(c[c.reported.notna()].groupby(['stage','program']).size())
panel=pd.read_csv(out.parent/'joint/panel.csv.gz').query("stage in ['lower','upper']").sort_values(['edition','stage','code','year'])
assert not panel.duplicated(['edition','stage','code','year']).any()
assert np.allclose(panel.gross,100*panel.roll/panel.age,equal_nan=True)
panel['net']=panel.net.where(panel.net.between(0,100)&(100*panel.outside/panel.age+panel.net-100).abs().le(.01))
panel['gross']=panel.gross.where(panel.gross.gt(0))
rows=[]
for (edition,stage),g in panel.groupby(['edition','stage']):
    a=g.set_index(['code','year'])
    years=pd.MultiIndex.from_product([g.code.unique(),range(2004,2027)],names=['code','year'])
    fields=['net','gross','duration','entry','age','clean']
    def at(lag):
        index=pd.MultiIndex.from_arrays([years.get_level_values(0),years.get_level_values(1)-lag],names=['code','year'])
        return a[fields].reindex(index).set_axis(years)
    observations={i:at(i) for i in range(11)}
    z=observations[4][['entry','duration']].copy()
    for d in range(1,6):
        x=z[z.duration==d].copy()
        for k in range(3,d+5):
            b=observations[k].reindex(x.index)
            x=x[x.entry.eq(b.entry)&x.duration.eq(b.duration)]
        if x.empty:continue
        for key in ['net','gross']:
            x[key]=sum(observations[k][key] for j in [3,4,5] for k in range(j,j+d))/(3*d)
            x[key+'_last']=sum(observations[k][key] for k in [3,4,5])/3
            x[key+'_mid']=observations[4][key]
            x[key+'_same']=observations[0][key]
            x[key+'_first']=sum(observations[k][key] for k in range(d+2,d+5))/3
        x['clean']=pd.concat([observations[k].clean for k in range(3,d+5)],axis=1).eq(True).all(axis=1).reindex(x.index)
        x['stage']=stage
        x['edition']=edition
        x['last_age']=x.entry+x.duration-1
        x['young_age']=x.last_age+3
        x['old_age']=x.last_age+5
        x=x.reset_index()
        x['first_exposure']=x.year-d-4
        x['last_exposure']=x.year-3
        x['birth_first']=x.year-x.old_age
        x['birth_last']=x.year-x.young_age
        rows.append(x)
e=pd.concat(rows,ignore_index=True)
assert not e.duplicated(['edition','stage','code','year']).any(),e[e.duplicated(['edition','stage','code','year'])].head()
e.to_csv(out/'exposures.csv.gz',index=False,compression={'method':'gzip','mtime':0})
print(e.groupby(['stage','edition'])[['net','gross']].count())
