import json,csv
from pathlib import Path
root=Path('/Users/treymenefee/atlas-work-2026-11-23/lead_verify/mirror/data/data');variables=['fertility','lsc','sec','urban','gdppc_log'];data={v:{(r[0],int(r[1])):r[2] for r in json.load((root/(v+'.json')).open()) if r[2] is not None} for v in variables};waves=[('KHM',1998,'KH National Health Survey women'),('VNM',2005,'VN AIS women'),('IDN',2007,'ID IYARHS never-married youth'),('IDN',2012,'ID ARH never-married youth'),('IDN',2017,'ID ARH never-married youth'),('CHN',2020,'CFPS conditional respondents'),('CHN',2022,'CFPS conditional respondents')]
with open('macro_context.csv','w',newline='') as f:
 w=csv.writer(f);w.writerow(['iso3','year','survey_population','fertility_period','lower_secondary','secondary','urban_share_pct','gdppc_level_file_named_gdppc_log'])
 for c,y,label in waves:w.writerow([c,y,label,*[data[v].get((c,y),'') for v in variables]])
print('linked country-year context for',len(waves),'survey-waves; blank means source not available')
