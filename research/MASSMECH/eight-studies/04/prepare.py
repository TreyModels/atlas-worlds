"""Optional refresh of 2000-2019 national aggregate extracts. See README."""
from pathlib import Path
import pandas as pd, hashlib, sys
from zipfile import ZipFile
H,R=map(Path,sys.argv[1:])
D=Path('data')
op=R/'astra-inputs/OPRI-202602.zip'
wp=R/'fertility-feedback/WPP2024_Fertility_by_Age5.csv.gz'
sd=R/'comparative-transitions-dec26/sdg202611.zip'
def read(f,member,keys):
    with ZipFile(f) as z, z.open(member) as fp:
        blocks=pd.read_csv(fp,chunksize=200000,usecols=['INDICATOR_ID','COUNTRY_ID','YEAR','VALUE'],dtype={'INDICATOR_ID':str})
        frame=pd.concat([d[d.INDICATOR_ID.isin(keys)&d.YEAR.between(2000,2019)] for d in blocks])
        return frame.pivot(index=['COUNTRY_ID','YEAR'],columns='INDICATOR_ID',values='VALUE').rename_axis(index=['code','year'])
en=H/'fertility_enrolment_systems.csv'
bu=H/'fertility_budget_systems.csv'
co=H/'feedback_pairs.csv'
d=pd.read_csv(en).query('start==2000 & units=="headcount"')
d.to_csv(D/'enrolment.csv',index=False)
codes=d.query('stage=="primary"').code
pd.read_csv(bu).query('start==2000 & stage=="primary"').to_csv(D/'budget.csv',index=False)
pd.read_csv(co).query('method=="global_long" & measure=="post"')[['code','region','primary0','primary','lower0','lower','f0','fewer','base_income']].to_csv(D/'cohorts.csv',index=False)
w=pd.read_csv(wp,usecols=['ISO3_code','Variant','Time','Births','AgeGrpStart'])
w=w[w.ISO3_code.isin(codes)&w.Time.between(1975,2019)&w.Variant.eq('Medium')]
assert w.groupby(['ISO3_code','Time']).AgeGrpStart.nunique().eq(9).all()
w.groupby(['ISO3_code','Time']).Births.sum().rename_axis(index=['code','year']).to_csv(D/'births.csv')
opd=read(op,'OPRI_DATA_NATIONAL.csv','SAP.1 SAP.2 SAP.3 299905 299932 999975 999976 999977 999978 20162'.split())
sdd=read(sd,'SDG_DATA_NATIONAL.csv',['CR.MOD.1'])
annual=opd.join(sdd)
annual[annual.index.get_level_values('code').isin(codes)].to_csv(D/'annual.csv')
(D/'sources.sha256').write_text(''.join(hashlib.sha256(f.read_bytes()).hexdigest()+'  '+f.name+'\n' for f in [op,wp,sd,en,bu,co]))
