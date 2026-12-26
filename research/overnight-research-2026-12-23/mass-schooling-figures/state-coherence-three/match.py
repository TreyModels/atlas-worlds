"""Same-year comparisons of three baseline service densities and later school changes."""
from pathlib import Path
from itertools import combinations
import json
import runpy
import shutil
import tempfile
from zipfile import ZipFile
import numpy as np
import pandas as pd

root = Path(__file__).resolve().parent
fig = root.parent
raw = Path.home()/'overnight-research-local'
mirror = Path.home()/'deepseek-local/atlas-discovery/data/source_panel'
services=['beds','police','public_admin_employment_share']
with tempfile.TemporaryDirectory() as scratch:
    source=shutil.copy(fig/'overnight-matrices/luna-infrastructure/prepare.py',scratch)
    inputs=runpy.run_path(source)['tables']
panel=pd.concat([inputs[s].set_index(['code','year']).value.rename(s) for s in services],axis=1).dropna()
gdp=pd.read_csv(next((raw/'historical/anchors').glob('gdp-per-capita-maddison*.csv'))).rename(columns={'Code':'code','Year':'year'}).dropna(subset=['code'])
panel=panel.join(np.log(gdp.set_index(['code','year'])['GDP per capita']).rename('income'))
urban=pd.DataFrame(json.loads((mirror/'urban.json').read_text()),columns=['code','year','urban'])
panel=panel.join(urban.set_index(['code','year'])).dropna().reset_index()
regions=json.loads((mirror/'meta.json').read_text())
panel['region']=panel.code.map({k:v['region'] for k,v in regions.items() if v['region']!='Aggregates'})
panel=panel.dropna().query('year<=2019').copy()
panel['score']=panel.groupby('year')[services].rank(pct=True).mean(axis=1)*100
for stage in ['primary','lower','upper','tertiary']:
    if stage=='tertiary':
        with ZipFile(raw/'comparative-transitions-dec26/sdg202611.zip') as z:
            chunks=pd.read_csv(z.open('SDG_DATA_NATIONAL.csv'),chunksize=200000,low_memory=False)
            tab=pd.concat([c[(c.INDICATOR_ID=='GER.5T8')&c.MAGNITUDE.isna()&c.QUALIFIER.isna()] for c in chunks])
        wide=tab.pivot(index='COUNTRY_ID',columns='YEAR',values='VALUE')
    else:
        index=['primary','lower','upper'].index(stage)+1
        a=np.load(fig/f'observed-audit/draws/CR.{index}-chart.npz')
        wide=pd.DataFrame(np.where(a['reported'],a['values'][:,:,0],np.nan),index=a['codes'],columns=a['years'])
    v=wide.rename_axis(index='code',columns='year').stack().rename(stage).reset_index()
    later=v.copy();later.year-=5;later.rename(columns={stage:stage+'_end'},inplace=True)
    panel=panel.merge(v,on=['code','year'],how='left').merge(later,on=['code','year'],how='left')
panel.to_csv(root/'inputs.csv',index=False)
rows=[];coverage=[]
stages=['primary','lower','upper','tertiary']
for design in stages+['common']:
    levels=stages if design=='common' else [design]
    data=panel.dropna(subset=levels+[s+'_end' for s in levels])
    for rule in ['all three higher','at least two higher','tight income']:
        candidates=[]
        for year,block in data.groupby('year'):
            for a,b in combinations(block.itertuples(),2):
                if a.score<b.score:a,b=b,a
                diff=[(a.income-b.income)/(.1 if rule=='tight income' else .25),(a.urban-b.urban)/10]
                diff.extend((getattr(a,s)-getattr(b,s))/5 for s in levels)
                count=sum(getattr(a,s)>getattr(b,s) for s in services)
                if count<(2 if rule=='at least two higher' else 3) or a.score-b.score<10 or max(map(abs,diff))>1:continue
                candidates.append((sum(t*t for t in diff),a.code,b.code,year,a,b))
        used=set()
        for _,hi,lo,year,a,b in sorted(candidates,key=lambda v:v[:4]):
            if hi in used or lo in used:continue
            used.update([hi,lo])
            for s in levels:
                rows.append(dict(design=design,rule=rule,stage=s,year=year,high=hi,low=lo,
                    score_gap=a.score-b.score,income_diff=a.income-b.income,urban_diff=a.urban-b.urban,
                    initial_diff=getattr(a,s)-getattr(b,s),gain_diff=(getattr(a,s+'_end')-getattr(a,s))-(getattr(b,s+'_end')-getattr(b,s))))
        coverage.append(dict(design=design,rule=rule,eligible_systems=data.code.nunique(),eligible_windows=len(data),matched_pairs=len(used)//2))
pd.DataFrame(rows).to_csv(root/'pairs.csv',index=False)
pd.DataFrame(coverage).to_csv(root/'coverage.csv',index=False)
