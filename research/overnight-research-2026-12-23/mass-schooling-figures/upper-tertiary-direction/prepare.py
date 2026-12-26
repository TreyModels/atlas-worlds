"""Extract national counts from the pinned UIS panel and Eurostat/OECD source releases."""
import json
import hashlib
from pathlib import Path
import pandas as pd
import numpy as np

here=Path(__file__).resolve().parent
root=here.parent.parent
cache=Path.home()/'overnight-research-local/cross-level-dec26'
uis=Path.home()/'overnight-research-local-audit-dec26/study/cross-level-dec26/annual_panel.csv.gz'
geo=dict(item.split(':') for item in """
GE:GEO AL:ALB AT:AUT BA:BIH BE:BEL BG:BGR CH:CHE CY:CYP CZ:CZE DE:DEU DK:DNK EE:EST EL:GRC
ES:ESP FI:FIN FR:FRA HR:HRV HU:HUN IE:IRL IS:ISL IT:ITA LI:LIE LT:LTU LU:LUX LV:LVA
ME:MNE MK:MKD MT:MLT NL:NLD NO:NOR PL:POL PT:PRT RO:ROU RS:SRB SE:SWE SI:SVN
SK:SVK TR:TUR UK:GBR XK:XKX""".split())
rows=[]
def add(code,year,provider,name,val,flag):
    rows.append(dict(code=code,year=int(year),provider=provider,measure=name,
                     value=val,flag=flag))
files=sorted(cache.glob('educ_uoe_*.json'))
for file in files:
    for series in json.loads(file.read_bytes())['series']['docs']:
        dims=series['dimensions']
        if dims['geo'] not in geo:continue
        name={'ED3':'grad','ED344_354':'eligible_grad','ED6':'entrant'}[dims['isced11']]
        flags=dict(series['observations_attributes']).get('OBS_FLAG','')
        if isinstance(flags,str):flags=[flags]*len(series['period'])
        assert len(flags)==len(series['period'])
        for y,v,f in zip(series['period'],series['value'],flags):
            add(geo[dims['geo']],y,'Eurostat',name,pd.to_numeric(v,errors='coerce'),f or '')
bins={'Y_LT10','Y50T54','Y55T59','Y60T64','Y_GE65','_U'}|{f'Y{i}' for i in range(10,50)}
for stem,name in [('oecd_grad','grad'),('oecd_bach','entrant')]:
    file=cache/(stem+'.csv');files.append(file)
    d=pd.read_csv(file)
    assert d.UNIT_MULT.eq(0).all() and not d.duplicated(['REF_AREA','TIME_PERIOD','AGE']).any()
    for (c,y),g in d.groupby(['REF_AREA','TIME_PERIOD']):
        available=g.dropna(subset=['OBS_VALUE']).set_index('AGE')
        if '_T' in available.index:part=available.loc[['_T']]
        elif bins<=set(available.index):part=available.loc[sorted(bins)]
        else:continue
        add(c,y,'OECD',name,part.OBS_VALUE.sum(),''.join(sorted(set(part.OBS_STATUS.dropna())-{'A'})))
raw=pd.DataFrame(rows)
raw.to_csv(here/'reported_flows.csv.gz',index=False,compression={'method':'gzip','mtime':0})
# Remove provisional, estimated and nonstandard OECD values from the main flow data.
raw['used']=raw.value.where(~raw.flag.str.contains('[epW]') & raw.value.gt(0))
wide=raw.pivot(index=['code','year','provider'],columns='measure',values='used').reset_index()
counts=wide.dropna(subset=['grad','entrant']).groupby(['code','provider']).size().unstack(fill_value=0)
counts['selected']=np.where(counts.Eurostat>=counts.OECD,'Eurostat','OECD')
counts.to_csv(here/'providers.csv')
def breaks(code,provider,fields):
    sub=raw[raw.code.eq(code)&raw.provider.eq(provider)&raw.measure.isin(fields)]
    return sorted(sub.loc[sub.flag.str.contains('b')|sub.value.eq(0),'year'].unique().tolist())
panel=pd.read_csv(uis,usecols=['code','year','upper_age','tertiary_age','upper_roll','tertiary_roll','tertiary_staff']).set_index(['code','year'])
idx=pd.MultiIndex.from_product([sorted(set(panel.index.get_level_values(0))|set(counts.index)),range(1970,2025)],names=['code','year'])
panel=panel.reindex(idx);d=wide.merge(counts.selected,left_on='code',right_index=True)
chosen=d[d.provider.eq(d.selected)].set_index(['code','year'])
panel[['grad','entrant']]=chosen[['grad','entrant']]
eu=wide[wide.provider.eq('Eurostat')].set_index(['code','year'])
panel['eligible_grad']=eu.eligible_grad
panel['eu_entrant']=eu.entrant
panel['eu_grad']=eu.grad
for label,fields in [('flow',['grad','entrant']),('direct_access',['eligible_grad','entrant']),('eu_all',['grad','entrant'])]:
    panel[label+'_segment']=0
    for code,provider in counts.selected.items():
        y=panel.loc[code].index
        panel.loc[code,label+'_segment']=np.searchsorted(breaks(code,provider if label=='flow' else 'Eurostat',fields),y,side='right')
published=root/'cross-level-dec26/annual_panel.csv.gz'
all_ages=pd.read_csv(published,usecols=['code','year','upper_age','tertiary_age']).set_index(['code','year'])
for age in ['upper_age','tertiary_age']:panel[age+'_official']=all_ages[age]
panel.reset_index().to_csv(here/'source.csv.gz',index=False,compression={'method':'gzip','mtime':0})
files += [uis]
(here/'sources.json').write_text(json.dumps({**{p.name:hashlib.sha256(p.read_bytes()).hexdigest() for p in files}, 'original_annual_panel':hashlib.sha256(published.read_bytes()).hexdigest()},indent=2)+'\n')
