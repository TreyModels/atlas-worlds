"""Extract female and male school ratios from public UIS and WDI distributions."""
from pathlib import Path
import pandas as pd
import hashlib, zipfile
import requests,urllib3
from concurrent.futures import ThreadPoolExecutor
urllib3.disable_warnings()
root=Path(__file__).resolve().parent
archive=Path.home()/'overnight-research-local'/'entry-validation'/'opri-tail'
key={'GER.3.F':'upper_f','GER.3.M':'upper_m','GER.2.F':'lower_f','GER.2.M':'lower_m',
     'GER.1.F':'primary_f','GER.1.M':'primary_m','GER.3':'upper_total','20071':'upper_roll_f','40041':'upper_roll_m'}
sources={'SE.TER.ENRR.FE':'tertiary_f','SE.TER.ENRR.MA':'tertiary_m'}


def wdi(slug):
    source='https://api.worldbank.org/v2/en/indicator/'+slug+'?downloadformat=csv'
    local=root/(slug+'.zip')
    if not local.is_file():
        r=requests.get(source,timeout=20,verify=False)
        r.raise_for_status()
        local.write_bytes(r.content)
    with zipfile.ZipFile(local) as z:
        n=next(n for n in z.namelist() if n.startswith('API_'))
        data=pd.read_csv(z.open(n),skiprows=4).set_index('Country Code').filter(regex=r'^\d{4}$')
        d=data.rename_axis('code').rename_axis('year',axis=1).stack().rename(sources[slug]).reset_index()
        d.year=d.year.astype(int)
        print(slug,len(d))
        return d.set_index(['code','year']),dict(url=source,sha256=hashlib.sha256(local.read_bytes()).hexdigest())


def uis():
    with zipfile.ZipFile(archive) as z:
        records=[]
        for m in pd.read_csv(z.open('OPRI_DATA_NATIONAL.csv'),chunksize=250000,dtype=str):
            a=m[m.INDICATOR_ID.isin(key)].copy()
            records.append(a)
        d=pd.concat(records)
        d['year']=d.YEAR.astype(int)
        d['code']=d.COUNTRY_ID
        d['variable']=d.INDICATOR_ID.map(key)
        d['value']=pd.to_numeric(d.VALUE,errors='coerce')
        print(d.groupby('variable').size())
        print(d.QUALIFIER.value_counts().head(5))
        assert not d.duplicated(['code','year','variable']).any()
        return d.pivot(index=['code','year'],columns='variable',values='value')


if __name__=='__main__':
    with ThreadPoolExecutor(2) as pool:
        other=list(pool.map(wdi,sources))
    data=uis()
    src=[x[1] for x in other]
    src.append(dict(url='UIS OPRI November 2026',sha256=hashlib.sha256(archive.read_bytes()).hexdigest()))
    pd.DataFrame(src).to_csv(root/'gender_sources.csv',index=False)
    a=pd.concat([data,*[x[0] for x in other]],axis=1).reset_index()
    codes=pd.read_csv(root/'panel.csv.gz',usecols=['code']).code.unique()
    a=a[a.code.isin(codes)&a.year.between(1991,2025)]
    a.to_csv(root/'gender.csv.gz',index=False,compression={'method':'gzip','mtime':0})
