import pandas as pd,numpy as np
from pathlib import Path
from zipfile import ZipFile
root=Path.home()/'overnight-research-local'
s=pd.read_csv('population_windows.csv').query("calendar=='disjoint' and measure=='survey' and gain==1 and pupils_late>0 and agecount_late<=0").copy()
s['shortfall']=s.predicted<=0
s['extra']=s.roll3-s.roll2*s.age3/s.age2*s.completion3/s.completion2
s['growth']=s.roll3-s.roll2
s['id']=s.iso+'-'+s.second_start.astype(str)
def extract(file,table,keys):
 with ZipFile(root/file) as z:
    d=pd.concat([x[x.COUNTRY_ID.isin(s.iso)&x.INDICATOR_ID.isin(keys)] for x in pd.read_csv(z.open(table+'_DATA_NATIONAL.csv'),dtype={'INDICATOR_ID':str},chunksize=200000,low_memory=False)])
    d.to_csv(table+'_source.csv',index=False)
    return d.pivot(index=['COUNTRY_ID','YEAR'],columns='INDICATOR_ID',values='VALUE').rename_axis(['iso','year']).reset_index()
o=extract('astra-inputs/OPRI-202602.zip','OPRI',['20070','20064','20170','SAP.3','SAP.2','999978','GTVP.3.V','ETOIP.3.PR','NERT.3.CP','NART.3','GER.3'])
c=extract('comparative-transitions-dec26/sdg202611.zip','SDG',['CR.2','CR.3','CR.MOD.2','CR.MOD.3'])
z=o.merge(c,how='outer').sort_values(['iso','year'])
z.to_csv('annual.csv',index=False)
for suffix,field in [('a','second_start'),('b','last')]:
 s=s.merge(z.add_suffix('_'+suffix),left_on=['iso',field],right_on=['iso_'+suffix,'year_'+suffix],how='left')
for col in ['20064','20170','GTVP.3.V','ETOIP.3.PR','NERT.3.CP','NART.3','GER.3','CR.3','CR.MOD.3','CR.MOD.2','999978']:
 s[col+'_change']=s[col+'_b']-s[col+'_a']
s['voc_change']=(s.roll3*s['GTVP.3.V_b']-s.roll2*s['GTVP.3.V_a'])/100
s['private_change']=(s.roll3*s['ETOIP.3.PR_b']-s.roll2*s['ETOIP.3.PR_a'])/100
s['teachers_pct']=100*s['20170_change']/s['20170_a']
s['model_pred']=s.agecount_late+100*np.log(s['CR.MOD.2_b']/s['CR.MOD.2_a'])/s.v
s['lower_change']=s['20064_change']/s['20064_a']*100
s.to_csv('cases.csv',index=False)
