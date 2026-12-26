"""Write a compact scorecard for every system in the original comparison."""
from pathlib import Path
import numpy as np
import pandas as pd

root=Path(__file__).resolve().parent
names=dict(item.split('=',1) for item in (
    'BRB=Barbados|CAN=Canada|CHL=Chile|CHN=China|CUB=Cuba|DMA=Dominica|FJI=Fiji|'
    'GBR=United Kingdom|GRC=Greece|IDN=Indonesia|ISL=Iceland|JAM=Jamaica|KAZ=Kazakhstan|'
    'KGZ=Kyrgyz Republic|KHM=Cambodia|KNA=St. Kitts and Nevis|KOR=Republic of Korea|'
    'LCA=St. Lucia|MAR=Morocco|MDV=Maldives|MKD=North Macedonia|MUS=Mauritius|PER=Peru|'
    'SRB=Serbia|SYC=Seychelles|UKR=Ukraine|URY=Uruguay|VCT=St. Vincent and the Grenadines|ZAF=South Africa').split('|'))
c=pd.read_csv(root/'country_changes.csv').query('age_shift==4').set_index('code')
t=pd.read_csv(root/'timing.csv').query('threshold==0.10').pivot(index='code',columns='driver',values='order')
s=pd.DataFrame({'system':c.index.map(names),'region':c.region,'expanded':c.expanded})
for k in ['roll','primary_pool','primary_pool_resident','lower_pool','teachers','public','gov_spend']:
    s[k+'_percent_change']=100*np.expm1(c[k+'_loggrowth'])
for k in ['primary_finishers','lower_roll','teachers','public_teachers','public','gov_spend']:
    s[k+'_order']=t[k]
s['upper_completion_change_pp']=c.upper_completion_change
s['lower_completion_change_pp']=c.lower_rate_change
s.sort_values(['expanded','system'],ascending=[False,True]).to_csv(root/'scorecard.csv',float_format='%.2f')
