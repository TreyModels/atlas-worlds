"""Extract only WIDE published MICS cells from the April 2026 archive.
Usage: python3 extract_wide.py path/to/wide_apr2026.csv
Source https://www.datocms-assets.com/41369/1779962350-wide_2026_apr_v2.csv
"""
import hashlib
import sys
from pathlib import Path
import pandas as pd
p=Path(sys.argv[1])
assert hashlib.sha256(p.read_bytes()).hexdigest()=='0743ca6887a7f4e2e70cb199b4e389e170257817bdca6635cd71c099b6e61798'
base=['iso_code','country','year','survey','wealth','category']
codes=['comp_prim_1524','comp_lowsec_1524','comp_upsec_2029','comp_higher_2yrs_2529']
cols=base+[k+s for k in codes for s in ('_m','_no')]
d=pd.read_csv(p,usecols=cols,encoding='latin1',low_memory=False)[cols]
m=d.loc[d.survey.eq('MICS') & d.category.eq('Wealth')].copy()
m=m[m.wealth.str[-1].isin(list('1245'))].sort_values(['iso_code','year','wealth'])
assert len(m)
m.to_csv(Path(__file__).resolve().parent/'inputs'/'mics.csv',index=False)
print(len(m),m.iso_code.nunique(),m.year.min(),m.year.max(),m.duplicated(['iso_code','year','wealth']).sum())
