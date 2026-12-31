"""Prepare direct teacher counts, institution shares and professional status."""
from pathlib import Path
from zipfile import ZipFile
import pandas as pd
import numpy as np
import hashlib
out=Path(__file__).resolve().parent
root=Path.home()/'overnight-research-local'
inputs={'feb':('astra-inputs/OPRI-202602.zip','7e35482e817d63b0cf638fb695f8a9fd2df9139ae830c0d13f2eba4706d50eca'),'nov':('entry-validation/opri-tail','eac7b6f4ae6544974337d65e444330508b44ce94885b74364e59787be659bdac'),'sdg':('comparative-transitions-dec26/sdg202611.zip','cb74bb6a8d81f4aed1a173732545954a1ddd09008dbd55a4a14a4036723b0fea')}
def extract(ed,keys):
    path,token=inputs[ed]
    src=root/path
    assert hashlib.sha256(src.read_bytes()).hexdigest()==token
    kind='SDG' if ed=='sdg' else 'OPRI'
    with ZipFile(src) as z:
        labels=pd.read_csv(z.open(kind+'_LABEL.csv'),dtype=str)
        labels[labels.INDICATOR_ID.isin(keys)].to_csv(out/f'labels-{ed}.csv',index=False)
        rows=[]
        for q in pd.read_csv(z.open(kind+'_DATA_NATIONAL.csv'),chunksize=200000,dtype=str,keep_default_na=False):
            rows.append(q[q.INDICATOR_ID.isin(keys)&q.YEAR.astype(int).between(1998,2024)])
        t=pd.concat(rows).rename(columns={'INDICATOR_ID':'item','COUNTRY_ID':'code','YEAR':'year'})
        t['year']=t.year.astype(int)
        t['VALUE']=pd.to_numeric(t.VALUE)
        assert not t.duplicated(['code','year','item']).any()
        return t.pivot(index=['code','year'],columns='item',values='VALUE'),t.pivot(index=['code','year'],columns='item',values='QUALIFIER')
sdg,sflag=extract('sdg',[f'{k}.{j}' for k in ['PTRHC','TRTP','QUTPIS6'] for j in [1,2,3]])
panel=pd.read_csv(out.parent/'joint/panel.csv.gz').set_index(['edition','stage','code','year']).sort_index()
annual=[]
for ed in ['feb','nov']:
    p,f=extract(ed,['20162','20164','20170']+[f'ETOIP.{j}.{k}' for j in [1,2,3] for k in ['PU','PR']])
    for j,stage,key in [(1,'primary','20162'),(2,'lower','20164'),(3,'upper','20170')]:
        x=panel.loc[(ed,stage)].copy()
        x['staff']=p[key].where(p[key]>0)
        x['staff_flag']=f[key]
        x['staff_clean']=x.clean&x.staff_flag.eq('')
        x['ptr']=x.roll/x.staff
        x['age_count']=x.age-x.outside
        x['valid']=x.valid&x.age_count.gt(0)&x.staff.gt(0)
        for tag,sfx in [('private','PR'),('public','PU')]:
            col=f'ETOIP.{j}.{sfx}'
            x[tag]=p[col].where(p[col].between(0,100))
            x[tag+'_clean']=f[col].eq('')
        x['ownership']=(x.private+x.public-100).abs().le(.01)
        x['ownership_clean']=x.ownership&x.private_clean&x.public_clean
        x['private_count']=x.roll*x.private/100
        x['public_count']=x.roll*x.public/100
        if ed=='nov':
            for name,key in [('reported_ptr','PTRHC'),('professional','TRTP'),('academic','QUTPIS6')]:
                col=f'{key}.{j}'
                x[name]=sdg[col]
                x[name+'_clean']=sflag[col].eq('')
            x['ptr_match']=x.reported_ptr.gt(0)&((x.ptr/x.reported_ptr-1).abs()<=.001)
            x['verified_prof']=x.ptr_match&x.professional.between(0,100)&x.professional_clean&x.reported_ptr_clean&x.staff_clean
            x['qualified_count']=x.staff*x.professional/100
        x['edition']=ed
        x['stage']=stage
        annual.append(x.reset_index())
d=pd.concat(annual,ignore_index=True)
d.to_csv(out/'annual.csv.gz',index=False,compression={'method':'gzip','mtime':0})
print(d.groupby(['edition','stage'])[['valid','staff_clean','ownership','ownership_clean','ptr_match','verified_prof']].sum().to_string())
