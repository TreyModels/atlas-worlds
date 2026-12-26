"""Read the frozen four WDI series, three ADI roads series, and four UN-CTS personnel rates."""
import json
from pathlib import Path
import pandas as pd
from hashlib import sha256
root=Path(__file__).resolve().parent
raw=Path.home()/'overnight-research-local'
files=raw/'school-infrastructure'
def read(name):
    with (files/(name+'.json')).open() as f:
        m,records=json.load(f)
    assert m['sourceid']=='2' and int(m['pages'])==1
    return records
tables={}
for code,key in [('EG.ELC.ACCS.ZS','electricity'),('SH.MED.BEDS.ZS','beds'),('SH.MED.PHYS.ZS','physicians'),('SH.MED.NUMW.P3','nurses_midwives')]:
    records=read(code)
    rows=[(r['countryiso3code'],int(r['date']),r['value']) for r in records if r['value'] is not None and r['countryiso3code']]
    tables[key]=pd.DataFrame(rows,columns=['code','year','value'])
names={r['country']['value']:r['countryiso3code'] for r in records if r['countryiso3code']}
names.update({'Bahamas':'BHS','Bolivia (Plurinational State of)':'BOL','China, Hong Kong Special Administrative Region':'HKG',
              'China, Macao Special Administrative Region':'MAC','Côte d’Ivoire':'CIV','Egypt':'EGY','Kosovo under UNSCR 1244':'XKX',
              'Kyrgyzstan':'KGZ','Netherlands (Kingdom of the)':'NLD','Puerto Rico':'PRI','Republic of Korea':'KOR',
              'Republic of Moldova':'MDA','Saint Kitts and Nevis':'KNA','Saint Lucia':'LCA','Saint Vincent and the Grenadines':'VCT',
              'Slovakia':'SVK','State of Palestine':'PSE','Türkiye':'TUR','United Republic of Tanzania':'TZA','United States of America':'USA'})
q=pd.read_csv(files/'cjs-rates.csv');q=q[q.Sex=='Total'].copy()
q['code']=q.Country.map(names)
q.loc[q.code.isna(),['Country']].drop_duplicates().to_csv(root/'unmapped_justice.csv',index=False)
q=q.dropna(subset=['code'])
for category,name in [('Police personel','police'),('Police personel - responsible for administration','police_admin'),
                      ('Professional Judges or Magistrate','judges'),('Prosecution personnel','prosecutors')]:
    a=q[q.Category==category].melt(id_vars=['code'],value_vars=[c for c in q if c.isdigit()],var_name='year',value_name='value').dropna()
    a.year=a.year.astype(int);a.value=pd.to_numeric(a.value)
    tables[name]=a
road_paths=[]
for code,key in [('IS.ROD.TOTL.KM','road_km'),('IS.ROD.PAVE.ZS','paved_share'),('IS.ROD.DNST.K2','road_density')]:
    path=raw/'road-coverage'/(code+'.json')
    meta,records=json.loads(path.read_bytes())
    assert int(meta['sourceid'])==11
    road_paths.append(path)
    rows=[(v['country']['id'],int(v['date']),v['value']) for v in records if v['value'] is not None]
    tables[key]=pd.DataFrame(rows,columns=['code','year','value'])
# ISIC Rev.4 O includes public administration, defence and compulsory social security.
ilo=pd.read_csv(files/'ilo_activity',low_memory=False)
ilo=ilo[ilo.sex.eq('SEX_T') & ilo.classif1.isin(['ECO_ISIC4_O','ECO_ISIC4_TOTAL'])
        & ilo.source.str.startswith(('BA:','BB:')) & ilo.obs_status.isna() & ilo.time.between(1990,2024)]
w=ilo.pivot(index=['ref_area','source','time'],columns='classif1',values='obs_value').dropna()
w['value']=100*w.ECO_ISIC4_O/w.ECO_ISIC4_TOTAL.where(w.ECO_ISIC4_TOTAL>0)
w=w[w.value.between(0,100)].reset_index()
choices=w.groupby(['ref_area','source']).size().rename('years').reset_index().sort_values(
    ['ref_area','years','source'],ascending=[True,False,True]).drop_duplicates('ref_area')
choices.to_csv(root/'administration_sources.csv',index=False)
tables['public_admin_employment_share']=w.merge(choices,on=['ref_area','source']).rename(
    columns={'ref_area':'code','time':'year'})[['code','year','value']]
def indicators():
    return {name:table.pivot(index='code',columns='year',values='value') for name,table in tables.items()}
checks=[p for p in files.glob('*.json') if p.name.startswith(('EG.','SH.'))]+[files/'cjs-rates.csv',files/'ilo_activity']+road_paths
pd.DataFrame([dict(file=p.name,sha256=sha256(p.read_bytes()).hexdigest()) for p in checks]).to_csv(root/'source_hashes.csv',index=False)
