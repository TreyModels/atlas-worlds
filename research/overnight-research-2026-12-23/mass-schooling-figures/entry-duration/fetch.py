"""Fetch the public series used in the archived extracts. Usage: python fetch.py CACHE"""
import csv
import subprocess
import sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from urllib.parse import urlencode

out = Path(__file__).resolve().parent
raw = Path(sys.argv[1])
raw.mkdir(parents=True, exist_ok=True)
codes = '+'.join(row['code'] for row in csv.DictReader((out.parent/'shrinking-cohorts/scorecard.csv').open()))
def euro(table, classification):
    params = {classification:'ED3', 'sex':'T', 'age':'TOTAL', 'unit':'NR', 'untilTimePeriod':'2019'}
    return 'https://ec.europa.eu/eurostat/api/dissemination/statistics/1.0/data/' + table + '?' + urlencode(params)

root = 'https://sdmx.oecd.org/public/rest/data/OECD.EDU.IMEP,DSD_EAG_UOE_NON_FIN_STUD@DF_UOE_NF_RAW_RPTR,1.1/'
fields = [codes,'ISCED11_3+ISCED11_34+ISCED11_35','','','','','','A','','','','','','_T','']
jobs = {
    'new_entry.json':euro('educ_uoe_ent01','isced11'),
    'new_roll.json':euro('educ_uoe_enra02','isced11'),
    'new_grad.json':euro('educ_uoe_grad01','isced11'),
    'old_entry.json':euro('educ_entr2tl','isced97'),
    'old_roll.json':euro('educ_enrl1tl','isced97'),
    'repetition.csv':root+'.'.join(fields)+'?format=csvfile&startPeriod=2000&endPeriod=2019',
    'past_epop.rda':'https://raw.githubusercontent.com/guyabel/wcde/7718de665497c7b9e7cc576827f74250bafad3b2/data/past_epop.rda'
}
def fetch(item):
    name,url = item
    subprocess.run(['curl','--cacert',str(raw/'cacert.pem'),'-fsSL','--retry','2','--max-time','100',url,'-o',str(raw/name)],check=True)
    print(name,(raw/name).stat().st_size,flush=True)
if __name__=='__main__':
    subprocess.run(['curl','-fsSL','https://curl.se/ca/cacert.pem','-o',str(raw/'cacert.pem')],check=True)
    with ThreadPoolExecutor(max_workers=4) as pool:
        list(pool.map(fetch,jobs.items()))
