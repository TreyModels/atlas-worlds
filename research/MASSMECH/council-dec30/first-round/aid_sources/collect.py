"""Public source snapshots. Run python3 collect.py fetch then python3 collect.py build."""
from pathlib import Path
import hashlib
import io
import json
import sys
import urllib.request
import zipfile
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timezone
import pandas as pd

ROOT = Path(__file__).resolve().parent
RAW = ROOT / 'sources'
RAW.mkdir(exist_ok=True)
OECD = 'https://sdmx.oecd.org/dcd-public/rest/data/OECD.DCD.FSD,DSD_CRS@DF_CRS,1.8/'
EFW = 'https://world-education-blog.org/wp-content/uploads/2024/10/EFW2024_Data_1021.zip'
WDI = 'https://api.worldbank.org/v2/country/all/indicator/'
INDICATORS = ['DT.ODA.ODAT.XP.ZS', 'DT.ODA.ODAT.GN.ZS', 'DT.ODA.ODAT.CD',
              'SE.XPD.TOTL.GD.ZS', 'SE.XPD.TOTL.GB.ZS', 'NY.GDP.MKTP.CD']
SOURCES = {'efw.zip': EFW, 'countries.json': 'https://api.worldbank.org/v2/country?format=json&per_page=400',
           'structure.xml': 'https://sdmx.oecd.org/dcd-public/rest/dataflow/OECD.DCD.FSD/DSD_CRS@DF_CRS/1.8?references=all'}
for code in INDICATORS:
    SOURCES[code+'.json'] = WDI+code+'?format=json&per_page=20000&date=1998:2025'
SECTORS = '110+111+112+113+114+11220+11260+11320+11420+51010'
for start in range(1998, 2026, 4):
    for name, key in {
        'all': f'ALLD..{SECTORS}.100+11+13._T._T.D+C.Q._T..USD',
        'donor': f'USA+GBR+5WB002+5WB001..{SECTORS}.100+11+13+14._T._T.D+C.Q._T..USD',
        'modality': 'ALLD..110+51010.100._T.A01+A02+E01+E02+B03.D.Q._T..USD',
    }.items():
        SOURCES[f'{name}_{start}.csv'] = OECD+key+f'?format=csvfilewithlabels&startPeriod={start}&endPeriod={start+3}'

for start in [2002, 2006, 2010, 2014, 2018, 2020, 2024]:
    key = 'USA+GBR..11220+11260+11320+11420.11...D.Q.DD..USD'
    end = 2019 if start == 2018 else min(2025, start+3)
    SOURCES[f'agency_{start}.csv'] = OECD+key+f'?format=csvfilewithlabels&startPeriod={start}&endPeriod={end}'

def digest(data):
    return hashlib.sha256(data).hexdigest()

def fetch(item):
    name, url = item
    dest = RAW / name
    if dest.exists() or name == 'modality_1998.csv':
        return
    try:
        req = urllib.request.Request(url, headers={'User-Agent':'Mozilla/5.0'})
        with urllib.request.urlopen(req, timeout=45) as response:
            data = response.read()
        if name.endswith('.csv') and not data.startswith(b'STRUCTURE,'):
            raise ValueError('missing OECD header')
        if name.endswith('.json') and not isinstance(json.loads(data)[1], list):
            raise ValueError('invalid WDI response')
        if name.endswith('.zip') and not zipfile.is_zipfile(io.BytesIO(data)):
            raise ValueError('invalid EFW archive')
        dest.write_bytes(data)
        print(name, len(data), flush=True)
    except Exception as error:
        print(name, error, flush=True)

if __name__ == '__main__' and sys.argv[1] == 'fetch':
    with ThreadPoolExecutor(max_workers=3) as pool:
        list(pool.map(fetch, SOURCES.items()))
    sys.exit()

def write(frame, name):
    frame.to_csv(ROOT / (name+'.csv'), index=False)
    print(name, len(frame), frame.code.nunique(), frame.year.min(), frame.year.max())

def wdi():
    countries = json.loads((RAW/'countries.json').read_bytes())[1]
    codes = {x['id'] for x in countries if x['region']['id'] != 'NA'}
    items = []
    for name in INDICATORS:
        meta, rows = json.loads((RAW/(name+'.json')).read_bytes())
        assert meta['pages'] == 1 and meta['total'] == len(rows)
        items.extend((r['countryiso3code'], int(r['date']), name, r['value'])
                     for r in rows if r['countryiso3code'] in codes)
    frame = pd.DataFrame(items, columns=['code','year','indicator','value'])
    frame = frame.pivot(index=['code','year'], columns='indicator', values='value').reset_index()
    write(frame, 'wdi')
    return codes

def efw(codes):
    columns = ['iso3','year','countryname','aid_educ_curr','aid_educ_const',
               'gov_exp_educ_us','gov_educgdp','gov_educgdp_pri','gov_educgdp_lowsecd',
               'gov_educgdp_uppersecd','gov_educgdp_secd','gov_educgdp_teriary',
               'b_total_expend','b_total_expend_foreign','b_educ','b_educ_foreign']
    with zipfile.ZipFile(RAW/'efw.zip') as archive:
        data = archive.read('EFW2024_1021/efwdatabase_full.dta')
    frame = pd.read_stata(io.BytesIO(data), columns=columns, convert_categoricals=False)
    frame = frame.loc[frame.iso3.isin(codes) & frame.year.notna()].rename(columns={'iso3':'code'})
    frame.year = frame.year.astype(int)
    assert not frame.duplicated(['code','year']).any()
    for field in ['b_total_expend', 'b_educ']:
        total = frame[field]
        foreign = frame[field+'_foreign']
        valid = total.gt(0) & foreign.ge(0) & foreign.le(total)
        frame[field+'_foreign_pct'] = (100 * foreign / total).where(valid)
        frame[field+'_invalid_pair'] = (total.notna() & foreign.notna() & ~valid)
    write(frame, 'efw')

def crs(codes):
    fields = ['RECIPIENT','Recipient','TIME_PERIOD','DONOR','Donor','SECTOR','Sector',
              'MEASURE','Measure','FLOW_TYPE','Flow type','MODALITY','Modality',
              'OBS_VALUE','BASE_PER','UNIT_MEASURE','UNIT_MULT','PRICE_BASE','MD_DIM',
              'OBS_STATUS','DONOR_AGENCY']
    agency = {'Agency for International Development':'USAID',
              'Department for International Development':'DFID',
              'Foreign, Commonwealth and Development Office':'FCDO'}
    combined = []
    for name in sorted(SOURCES):
        if not name.endswith('.csv') or not (RAW/name).exists():
            continue
        frame = pd.read_csv(RAW/name, usecols=fields, keep_default_na=False)
        assert frame.UNIT_MEASURE.eq('USD').all() and frame.UNIT_MULT.eq(6).all()
        assert frame.BASE_PER.eq(2024).all() and frame.PRICE_BASE.eq('Q').all()
        frame = frame.loc[frame.RECIPIENT.isin(codes)].copy()
        frame['source'] = name
        frame = frame.rename(columns={'RECIPIENT':'code','TIME_PERIOD':'year',
                                      'OBS_VALUE':'usd_million_2024'})
        if name.startswith('agency'):
            assert frame.MD_DIM.eq('DD').all()
            frame = frame.loc[frame.DONOR_AGENCY.isin(agency)].copy()
            frame['agency'] = frame.DONOR_AGENCY.map(agency)
            keys = ['code','year','DONOR','agency','SECTOR','Sector','source']
            grouped = frame.groupby(keys, as_index=False).usd_million_2024.agg(['sum','size'])
            combined.append(grouped.rename(columns={'sum':'usd_million_2024','size':'records'}))
        else:
            assert frame.MD_DIM.eq('_T').all()
            frame = frame.drop(columns=['DONOR_AGENCY','MD_DIM'])
            combined.append(frame)
    agency_rows = [x for x in combined if 'agency' in x]
    totals = pd.concat([x for x in combined if 'agency' not in x], ignore_index=True)
    assert not totals.duplicated(['code','year','DONOR','SECTOR','MEASURE','FLOW_TYPE','MODALITY']).any()
    write(totals, 'crs')
    if agency_rows:
        agencies = pd.concat(agency_rows, ignore_index=True)
        assert not agencies.duplicated(['code','year','agency','SECTOR']).any()
        grant = totals.query("MEASURE == 11 and FLOW_TYPE == 'D' and MODALITY == '_T'")
        keys = ['code','year','DONOR','SECTOR']
        by_donor = agencies.groupby(keys, as_index=False).usd_million_2024.sum()
        check = by_donor.merge(grant, on=keys, how='left', validate='one_to_one',
                               suffixes=('_agency','_national'))
        assert check.usd_million_2024_national.notna().all()
        assert (check.usd_million_2024_agency <= check.usd_million_2024_national + 1e-6).all()
        write(agencies, 'agency')

def inventory():
    rows = []
    for name, url in SOURCES.items():
        path = RAW/name
        if path.exists():
            raw = path.read_bytes()
            rows.append([name,url,digest(raw),len(raw),datetime.fromtimestamp(
                path.stat().st_mtime, timezone.utc).isoformat()])
        else:
            rows.append([name,url,'missing',0,''])
    pd.DataFrame(rows, columns=['file','url','sha256','bytes','file_time_utc']).to_csv(
        ROOT/'sources.csv', index=False)

if __name__ == '__main__':
    assert sys.argv[1] == 'build'
    inventory()
    missing = [name for name in SOURCES if not (RAW/name).exists()]
    assert missing == ['modality_1998.csv'], missing
    codes = wdi()
    efw(codes)
    crs(codes)
