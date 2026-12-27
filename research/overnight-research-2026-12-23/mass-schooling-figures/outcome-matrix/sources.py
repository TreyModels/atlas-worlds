"""Fetch national outcome series. Preserve survey dates and discard ambiguous duplicates."""
import json
import subprocess
from functools import lru_cache
from pathlib import Path
import hashlib

import pandas as pd

dest = Path(__file__).resolve().parent
cache = Path.home()/"overnight-research-local/outcome-matrix"
cache.mkdir(exist_ok=True)
@lru_cache(None)
def fetch(url):
    file = cache/hashlib.sha256(url.encode()).hexdigest()
    if file.exists():
        return file
    subprocess.run(['curl','-fsSL','--retry','2','--max-time','90',url,'-o',str(file)+'.tmp'],check=True)
    Path(str(file)+'.tmp').replace(file)
    return file

rows = []
for indicator, label in [('VC.IHR.PSRC.P5','homicide_rate'),('SP.M18.2024.FE.ZS','union_before_18')]:
    url = f'https://api.worldbank.org/v2/country/all/indicator/{indicator}?format=json&per_page=25000'
    meta, data = json.loads(fetch(url).read_bytes())
    assert meta['pages']==1
    rows.extend((v['countryiso3code'],v['date'],label,v['value']) for v in data if v['value'] is not None)

url = 'https://data.unodc.org/api/dataset/v1/reports/violent-offences/data?format=json&limit=10000&sex=Total&age=Total'
while url:
    page = json.loads(fetch(url).read_bytes())
    rows.extend((v['iso3_code'],v['year'],v['category'],v['value']) for v in page['data']
                if v['unitofmeasurement']=='Rate per 100,000 population' and v['category'] in ('Robbery','Serious assault'))
    url = page['meta']['next']

codes = pd.DataFrame(json.loads((Path.home()/'overnight-research-local/fertility-feedback/dhs_codes.json').read_bytes())['Data']).set_index('DHS_CountryCode').ISO3_CountryCode
for indicator,label in [('FE_AAFB_W_M25','median_first_birth_w25_29'),('MA_AAFM_W_M25','median_first_union_w25_29')]:
    url = f'https://api.dhsprogram.com/rest/dhs/data?indicatorIds={indicator}&surveyType=DHS&f=json&perpage=5000'
    page = json.loads(fetch(url).read_bytes())
    assert page['TotalPages']==1
    rows.extend((codes.get(v['DHS_CountryCode']),v['SurveyYear'],label,v['Value']) for v in page['Data']
                if v['IsTotal']==1 and v['CharacteristicId']==1000 and v['Value'] is not None)

marriage = pd.read_csv(fetch('https://ourworldindata.org/grapher/marriage-rate-per-1000-inhabitants.csv'))
rows.extend((c,y,'marriages_per_1000',v) for _,c,y,v in marriage.itertuples(index=False,name=None))
frame = pd.DataFrame(rows,columns=['code','year','outcome','value']).dropna().drop_duplicates()
frame['year']=frame.year.astype(int)
frame = frame.loc[frame.year.between(1990,2024) & (pd.to_numeric(frame.value)>=0)]
frame = frame[~frame.duplicated(['code','year','outcome'],keep=False)]
frame.sort_values(['outcome','code','year']).to_csv(dest/'outcomes.csv',index=False)
