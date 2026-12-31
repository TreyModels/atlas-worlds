"""Read observed ILOSTAT education-specific youth rates, rates and counts independently."""
from pathlib import Path
import pandas as pd
import numpy as np
import hashlib
out=Path(__file__).resolve().parent
src=Path.home()/'overnight-research-local/massmech-ilo'
files={'u':'UNE_DEAP_SEX_AGE_EDU_RT_A','e':'EMP_DWAP_SEX_AGE_EDU_RT_A','p':'EAP_DWAP_SEX_AGE_EDU_RT_A','uy':'UNE_3EAP_SEX_AGE_EDU_RT_A','ey':'EMP_3WAP_SEX_AGE_EDU_RT_A','py':'EAP_3WAP_SEX_AGE_EDU_RT_A','neet':'EIP_NEET_SEX_EDU_RT_A','u_count':'UNE_3UNE_SEX_AGE_EDU_NB_A','e_count':'EMP_3EMP_SEX_AGE_EDU_NB_A','p_count':'EAP_3EAP_SEX_AGE_EDU_NB_A','pop':'POP_3WAP_SEX_AGE_EDU_NB_A'}
age={'AGE_YTHADULT_Y15-24':'15-24','AGE_YTHBANDS_Y20-24':'20-24','AGE_YTHBANDS_Y25-29':'25-29'}
levels={'EDU_AGGREGATE_INT':'intermediate','EDU_AGGREGATE_ADV':'advanced','EDU_ISCED11_3':'upper','EDU_ISCED11_4':'postsecondary','EDU_ISCED11_5':'short_tertiary','EDU_ISCED11_6':'bachelor','EDU_ISCED11_7':'master','EDU_ISCED11_8':'doctorate'}
scope=pd.read_csv(out/'income.csv').set_index('iso_code').income_group
pieces=[]
ledger=[]
for key,fn in files.items():
    path=src/(fn+'.csv.gz')
    d=pd.read_csv(path,low_memory=False)
    x=d[d.sex.eq('SEX_T')&d.time.between(2000,2024)].copy()
    if key=='neet':
        x['age']='15-24'
        x['education']=x.classif1.map(levels)
    else:
        x['age']=x.classif1.map(age)
        x['education']=x.classif2.map(levels)
    x=x.dropna(subset=['education','age','obs_value'])
    x=x.rename(columns={'ref_area':'code','time':'year','obs_value':'value','obs_status':'flag'})
    x['source_note']=x.note_source.fillna('')
    x['indicator_note']=x.note_indicator.fillna('')
    x['class_note']=x.note_classif.fillna('')
    x['type']=key
    x=x[x.code.ne('USA')].copy()
    x['income']=x.code.map(scope)
    x['flag']=x.flag.fillna('')
    x['clean']=x.flag.eq('')&x.value.ge(0)
    if key not in ['u_count','e_count','p_count','pop']:x['clean'] &= x.value.le(100)
    assert not x.duplicated(['code','source','age','education','year']).any()
    pieces.append(x[['code','year','age','source','education','type','value','flag','clean','source_note','indicator_note','class_note','income']])
    ledger.append(dict(key=key,indicator=fn,sha256=hashlib.sha256(path.read_bytes()).hexdigest(),rows=len(x),countries=x.code.nunique(),clean=x.clean.sum()))
a=pd.concat(pieces,ignore_index=True)
a.to_csv(out/'observed.csv.gz',index=False,compression={'method':'gzip','mtime':0})
pd.DataFrame(ledger).to_csv(out/'inputs.csv',index=False)
print(a.groupby(['type','age','education']).agg(n=('code','nunique'),rows=('code','size'),clean=('clean','sum')).query("education in ['intermediate','advanced','upper']").to_string()[:1300])
print('China',a.query("code=='CHN'").year.unique(),a.query("code=='CHN'").source.unique())
