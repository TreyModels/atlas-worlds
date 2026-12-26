"""Record source identities and audit the comparative indicator catalogues."""
import argparse
import hashlib
import json
from pathlib import Path
from zipfile import ZipFile

import pandas as pd

out = Path(__file__).resolve().parent
parser = argparse.ArgumentParser(description=__doc__)
parser.add_argument('raw', type=Path, help='parent of entry-duration, entry-validation, astra-inputs, comparative-transitions-dec26')
raw = parser.parse_args().raw
v = raw/'entry-validation'
e = raw/'entry-duration'
rev = '7718de665497c7b9e7cc576827f74250bafad3b2'
iso = '145f1ad3caff212ed25f42b0ee2c8b92a75af895'
euro = 'https://ec.europa.eu/eurostat/api/dissemination/statistics/1.0/data/'
def euro_url(table, axis):
    return euro + table + '?' + axis + '=ED3&sex=T&age=TOTAL&unit=NR&untilTimePeriod=2019'
sources = [(e/'past_epop.rda', f'https://raw.githubusercontent.com/guyabel/wcde/{rev}/data/past_epop.rda'),
           (v/'iso.csv', f'https://raw.githubusercontent.com/lukes/ISO-3166-Countries-with-Regional-Codes/{iso}/all/all.csv'),
           (e/'old_entry.json',euro_url('educ_entr2tl','isced97')),
           (e/'new_entry.json',euro_url('educ_uoe_ent01','isced11'))]
ledger = []
indicator = r'new entrants?|admissions?|intake'
level = r'upper[- ]secondary'
for path,prefix,vintage in [(raw/'astra-inputs/OPRI-202602.zip','OPRI','202602'),
                            (v/'opri-tail','OPRI','202611'),
                            (raw/'comparative-transitions-dec26/sdg202611.zip','SDG','202611')]:
    with ZipFile(path) as z:
        labels = pd.read_csv(z.open(prefix+'_LABEL.csv')).iloc[:,1].str.lower()
    count = (labels.str.contains(indicator,na=False) & labels.str.contains(level,na=False)).sum()
    ledger.append({'catalogue':f'UIS {prefix} {vintage}','labels':len(labels),'candidate_labels':int(count)})
    sources.append((path,f'https://download.uis.unesco.org/bdds/{vintage}/{prefix}.zip'))
url = 'https://api.worldbank.org/v2/source/12/indicator?format=json&per_page=10000'
data = json.loads((v/'edstats.json').read_text())
assert data[0]['pages'] == 1
labels = pd.Series([row['name'].lower() for row in data[1]])
ledger.append({'catalogue':'World Bank EdStats','labels':len(labels),'candidate_labels':int(
    (labels.str.contains(indicator)&labels.str.contains(level)).sum())})
sources.append((v/'edstats.json',url))
for flow in ['RAW_AGE','RAW_FIELD','STUD_TOTALS']:
    path = v/f'oecd_{flow}.txt'
    response = path.read_text().strip()
    assert response in ('NoResultsFound','NoRecordsFound'), response[:100]
    url = ('https://sdmx.oecd.org/public/rest/data/OECD.EDU.IMEP,DSD_EAG_UOE_NON_FIN_STUD@DF_UOE_NF_'
           +flow+',1.1/.ISCED11_3.NENT............?format=csvfile&startPeriod=1998&endPeriod=2019')
    sources.append((path,url))
    ledger.append({'catalogue':f'OECD UOE {flow}','response':response})
(out/'source_audit.json').write_text(json.dumps({'search':ledger,'inputs':[
    {'file':str(path.relative_to(raw)), 'url':url,'sha256':hashlib.sha256(path.read_bytes()).hexdigest()}
    for path,url in sources]},indent=2)+'\n')
