"""Direct national GER transition with rural baseline service observations."""
from pathlib import Path
from zipfile import ZipFile
import json
import re
import argparse
from urllib.request import urlopen
import numpy as np
import pandas as pd

out=Path(__file__).resolve().parent
parser=argparse.ArgumentParser()
parser.add_argument('--strict',action='store_true',help='Measure both services at or before the last below-20 observation')
strict=parser.parse_args().strict
prefix='strict_' if strict else ''
raw=Path.home()/'overnight-research-local'
def api(cache,url):
    p=Path('/tmp')/cache
    if not p.exists():
        p.write_bytes(urlopen(url,timeout=90).read())
    return json.loads(p.read_bytes())
base='https://api.dhsprogram.com/rest/dhs/'
records=[]
for page,name in enumerate(['dhs-rural-dpt.json','dhs-rural-page-2.json','dhs-rural-page-3.json'],1):
    data=api(name,base+f'data?indicatorIds=CH_VACC_C_DP3&breakdown=all&perpage=5000&f=json&page={page}')
    records+=data['Data']
assert len(set(x['DataId'] for x in records))==len(records)==data['RecordCount']
countries=api('dhs-rural-countries.json',base+'countries?f=json&perpage=300')['Data']
codes={c['DHS_CountryCode']:c['ISO3_CountryCode'] for c in countries}
rr=[]
for x in records:
    if x['CharacteristicId']!=3002 or x['CharacteristicLabel']!='Rural' or not x['IsPreferred']: continue
    y=int(x['SurveyYear']); label=x['SurveyYearLabel']
    yrs=re.findall(r'\d+',label)
    # Use last fieldwork year. Two- and four-digit endpoints both occur.
    if len(yrs)==2:
        end=int(yrs[-1]); end=end if end>=1000 else (y//100)*100+end
        if end<y-50: end+=100
        y=max(y,end)
    rr.append(dict(code=codes.get(x['DHS_CountryCode']),year=y,rural_dpt=float(x['Value']),survey=x['SurveyId'],label=label))
dhs=pd.DataFrame(rr).dropna(subset=['code'])
dhs.to_csv(out/'dhs_rural_dpt.csv',index=False)
r=api('rural-electricity.json','https://api.worldbank.org/v2/country/all/indicator/EG.ELC.ACCS.RU.ZS?format=json&per_page=30000')
assert int(r[0]['pages'])==1
elec={(x['countryiso3code'],int(x['date'])):x['value'] for x in r[1] if x['value'] is not None}
gdp=pd.read_csv(next((raw/'historical/anchors').glob('gdp-per-capita-maddison*.csv'))).dropna(subset=['Code']).set_index(['Code','Year'])['GDP per capita'].to_dict()
region=json.loads((Path.home()/'deepseek-local/atlas-discovery/data/source_panel/meta.json').read_text())
countries={c for c in region if region[c]['region'].strip() not in ('','Aggregates')}
events=[]
for file,table,stages in [('astra-inputs/OPRI-202602.zip','OPRI_DATA_NATIONAL.csv',['GER.1','GER.2','GER.3']),('comparative-transitions-dec26/sdg202611.zip','SDG_DATA_NATIONAL.csv',['GER.5T8'])]:
    with ZipFile(raw/file) as z:
        chunks=pd.read_csv(z.open(table),chunksize=450000,low_memory=False)
        d=pd.concat([c[c.INDICATOR_ID.isin(stages)&c.MAGNITUDE.isna()&c.QUALIFIER.isna()&c.COUNTRY_ID.isin(countries)] for c in chunks])
    for (stage,code),g in d.groupby(['INDICATOR_ID','COUNTRY_ID']):
        g=g.sort_values('YEAR')
        s=g.VALUE.to_numpy(); yr=g.YEAR.to_numpy()
        if s[0]>=20 or not np.any(s>=20):continue
        i=np.flatnonzero(s>=20)[0]; t=yr[i]
        if yr[i]-yr[i-1]>5 or s[i]>=50:continue
        hit=g[(g.YEAR>t)&(g.VALUE>=50)]
        service_year=yr[i-1] if strict else t
        h=dhs[(dhs.code==code)&dhs.year.between(service_year-5,service_year)].sort_values(['year','survey'])
        events.append(dict(stage=stage,code=code,year=t,previous_year=yr[i-1],start=s[i],income=gdp.get((code,t)),service_year=service_year,electric=elec.get((code,service_year)),dpt_year=None if h.empty else h.iloc[-1].year,dpt=None if h.empty else h.iloc[-1].rural_dpt,hit=None if hit.empty else hit.iloc[0].YEAR,last=yr[-1]))
e=pd.DataFrame(events); e.to_csv(out/(prefix+'events.csv'),index=False)
rows=[];pairs=[]
for st,g in e.groupby('stage'):
    complete=g.dropna(subset=['income','electric','dpt'])
    cand=[]
    for i,a in complete.iterrows():
        for j,b in complete.iterrows():
            di=abs(np.log(a.income/b.income)); de=abs(a.start-b.start); dy=abs(a.year-b.year)
            if di>.25 or de>5 or dy>5 or a.electric-b.electric<10 or a.dpt-b.dpt<10:continue
            cand.append((di/.25+de/5+dy/5,i,j))
    used=set()
    for _,i,j in sorted(cand):
        if i in used or j in used:continue
        used.update([i,j])
        a,b=e.loc[i],e.loc[j]
        pairs.append(dict(stage=st,high=a.code,low=b.code,year_high=a.year,year_low=b.year,elapsed_high=(a.hit if pd.notna(a.hit) else a['last'])-a.year,elapsed_low=(b.hit if pd.notna(b.hit) else b['last'])-b.year,event_high=pd.notna(a.hit),event_low=pd.notna(b.hit)))
    rows.append(dict(stage=st,crossings=len(g),electric=g.electric.notna().sum(),dpt=g.dpt.notna().sum(),joint=len(complete),reached50=complete.hit.notna().sum(),censored=complete.hit.isna().sum(),candidate_pairs=len(cand),matched_pairs=len(used)//2))
pd.DataFrame(rows).to_csv(out/(prefix+'coverage.csv'),index=False)
pd.DataFrame(pairs,columns=['stage','high','low','year_high','year_low','elapsed_high','elapsed_low','event_high','event_low']).to_csv(out/(prefix+'matched_pairs.csv'),index=False)
print(pd.DataFrame(rows).to_string(index=False))
