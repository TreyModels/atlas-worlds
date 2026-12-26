"""Fetch OECD UOE counts by age, with all other population dimensions fixed."""
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
import sys
import requests

dest = Path(sys.argv[1])
def fetch(item):
    label, level, measure = item
    url = ("https://sdmx.oecd.org/public/rest/data/OECD.EDU.IMEP,"
           "DSD_EAG_UOE_NON_FIN_STUD@DF_UOE_NF_RAW_AGE,1.1/"
           f".{level}.{measure}.FE._T._T._T.A._Z._Z.INST_EDU._T.PS._T.")
    response = requests.get(url, params={"format":"csvfile","startPeriod":2010},timeout=120)
    response.raise_for_status()
    (dest / (label+".csv")).write_bytes(response.content)

with ThreadPoolExecutor(max_workers=2) as pool:
    list(pool.map(fetch, [("oecd_grad","ISCED11_3","GRAD"),("oecd_bach","ISCED11_6","NENT")]))
