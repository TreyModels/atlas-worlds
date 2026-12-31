"""Retrieve the World Bank distribution of ILO modelled estimates and macro controls."""
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
import io, hashlib, zipfile, requests, urllib3, pandas as pd
urllib3.disable_warnings()
root = Path(__file__).resolve().parent
series = {
'SL.UEM.1524.ZS':'youth_u', 'SL.UEM.TOTL.ZS':'all_u',
'SL.TLF.ACTI.1524.ZS':'youth_lfp', 'SL.EMP.1524.SP.ZS':'youth_emp',
'SL.UEM.1524.NE.ZS':'reported_u', 'SL.UEM.NEET.ZS':'neet',
'SL.UEM.1524.FE.ZS':'women_u', 'SL.UEM.1524.MA.ZS':'men_u',
'NY.GDP.PCAP.KD':'gdp',
'SE.TER.ENRR':'tertiary_gross', 'SE.TER.ENRL':'tertiary_roll',
'SL.TLF.CACT.ZS':'all_lfp', 'SL.EMP.TOTL.SP.ZS':'all_emp'
}
def read(code):
    url=f'https://api.worldbank.org/v2/en/indicator/{code}?downloadformat=csv'
    file=root/(code+'.zip')
    if not file.exists():
        r=requests.get(url,verify=False,timeout=25)
        r.raise_for_status()
        file.write_bytes(r.content)
    z=zipfile.ZipFile(file)
    src=next(k for k in z.namelist() if k.startswith('API_'))
    data=pd.read_csv(z.open(src),skiprows=4)
    assert data['Indicator Code'].eq(code).all()
    name=data['Indicator Name'].iloc[0]
    revised=pd.read_csv(z.open(src),nrows=1,skiprows=2,header=None).iloc[0,1]
    table=data.set_index('Country Code').filter(regex=r'^\d{4}$').rename_axis('code').rename_axis('year',axis=1)
    column=table.stack().rename(series[code])
    print(code,name,len(column),flush=True)
    return column,dict(code=code,title=name,revised=revised,url=url,sha256=hashlib.sha256(file.read_bytes()).hexdigest())
def capture(code):
    try:
        return read(code)
    except Exception as e:
        print(code,type(e).__name__,str(e)[:80],flush=True)
        return None
if __name__=='__main__':
    with ThreadPoolExecutor(max_workers=4) as pool:
        results=[q for q in pool.map(capture,series) if q]
    if results:
        data=pd.concat([q[0] for q in results],axis=1).reset_index()
        data.year=data.year.astype(int)
        data.query('1991<=year<=2025').to_csv(root/'wdi.csv.gz',index=False,compression={'method':'gzip','mtime':0})
        pd.DataFrame([q[1] for q in results]).to_csv(root/'sources.csv',index=False)
