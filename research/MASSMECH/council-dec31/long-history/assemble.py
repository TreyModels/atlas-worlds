"""Combine national histories without imposing a common start year."""
from pathlib import Path
import os, hashlib
import pandas as pd
import numpy as np

root=Path(__file__).resolve().parent
raw=Path.home()/'overnight-research-local'
repo=Path(os.environ.get('MASSMECH_ROOT',root.parent.parent))
codes=set((root/'codes.txt').read_text().split())
blocks=[]
ledger=[]
def add(frame,source,prefix):
    frame=frame[frame.index.get_level_values('code').isin(codes)]
    assert not frame.index.duplicated().any(),source
    frame=frame.select_dtypes(include='number').replace([np.inf,-np.inf],np.nan).dropna(how='all')
    frame=frame.add_prefix(prefix)
    blocks.append(frame)
    for name,values in frame.items():
        q=values.dropna()
        if not q.empty:
            years=q.index.get_level_values('year')
            ledger.append((name,source,years.min(),years.max(),len(q),q.index.get_level_values('code').nunique()))
def read(file):
    return pd.read_csv(file,low_memory=False).rename(columns={'Code':'code','Year':'year','country_text_id':'code'}).set_index(['code','year'])
def log(x):
    return 100*np.log(x.where(x>0))
for pattern,name in [('gdp-per-capita*','maddison_gdp_pc'),('life-expectancy*','life_expectancy'),('children-born*','fertility'),
                    ('owid-mean*','schooling_years'),('average-years*','schooling_sex')]:
    f=next((raw/'historical/anchors').glob(pattern))
    d=read(f).drop(columns=['Entity','entity','owid_region','population'],errors='ignore')
    if len(d.columns)==1:d.columns=[name]
    add(d,f.name,'hist_')
for file in sorted((raw/'historical/expanded_matrix/owid').glob('*.csv')):
    a=read(file).iloc[:,1:2]
    a.columns=[file.stem]
    add(a,file.name,'health_')
add(read(root/'state_vdem.csv'),'V-Dem historical state series','state_')
a=pd.read_csv(repo.parent/'overnight-research-2026-12-23/global-history-dec26/historical_cells.csv')
assert not a.duplicated(['code','year','stage']).any()
for key in ['enrolment','named']:
    z=a.pivot(index=['code','year'],columns='stage',values=key).astype(float)
    add(z,'Lee-Lee historical reconstruction','lee_'+key+'_')
a=read(repo/'eight-studies/04/data/births.csv')
add(a,'births.csv','cohort_')
# Keep the 1998–2024 panel intact, including country-year specific observations.
modern=read(repo/'council-dec31/neural/panel.csv.gz')
modern=modern.loc[:,~modern.columns.str.startswith('finance_b_')]
add(modern,'Original MASSMECH national panel','modern_')
accounts=read(repo/'council-dec31/finance/annual.csv')
total=accounts.b_total_expend.where(accounts.b_total_expend>0)
parts=accounts.filter(regex=r'^b_').drop(columns='b_total_expend')
shares=100*parts.div(total,axis=0)
shares=shares.where(shares.ge(0)&shares.le(100))
add(shares,'Finance annual accounts, percent of total expenditures','finance_')
q=read(repo/'matrix-dec31/completion.csv')
for key in ['modelled','reported']:
    add(q.reset_index().pivot(index=['code','year'],columns='stage',values=key),'MASSMECH completion.csv','completion_'+key+'_')
a=pd.read_csv(root/'wdi.csv.gz').set_index(['Country Code','Indicator Code'])
a.index.names=['code','id']
a.columns=a.columns.astype(int)
a.columns.name='year'
keep='NY.GDP.PCAP.KD NY.GDP.MKTP.KD NY.GDP.PCAP.PP.KD NY.GDP.PCAP.KD.ZG NY.GDP.MKTP.KD.ZG NY.GDP.DEFL.KD.ZG NY.GNP.PCAP.KD NE.CON.PRVT.PC.KD NE.CON.GOVT.ZS NE.GDI.TOTL.ZS NE.TRD.GNFS.ZS NV.AGR.TOTL.ZS NV.IND.TOTL.ZS NV.IND.MANF.ZS NV.SRV.TOTL.ZS NV.AGR.EMPL.KD NV.IND.EMPL.KD NV.SRV.EMPL.KD SP.POP.TOTL SP.POP.GROW SP.POP.0014.TO.ZS SP.POP.1564.TO.ZS SP.POP.65UP.TO.ZS SP.POP.DPND SP.POP.DPND.YG SP.DYN.TFRT.IN SP.DYN.CBRT.IN SP.DYN.LE00.IN SP.DYN.IMRT.IN SP.URB.TOTL.IN.ZS SP.RUR.TOTL.ZS EN.POP.DNST EG.ELC.ACCS.ZS EG.ELC.ACCS.RU.ZS EG.ELC.ACCS.UR.ZS IT.NET.USER.ZS IT.CEL.SETS.P2 SH.IMM.IDPT SH.IMM.MEAS SH.STA.STNT.ZS SH.STA.BASS.ZS SH.H2O.BASW.ZS SH.XPD.CHEX.GD.ZS GC.TAX.TOTL.GD.ZS GC.REV.XGRT.GD.ZS GC.XPN.TOTL.GD.ZS GC.XPN.COMP.ZS DT.ODA.ODAT.GN.ZS DT.ODA.ALLD.CD DT.ODA.ODAT.PC SI.POV.GINI SI.POV.DDAY SI.POV.NAHC FP.CPI.TOTL.ZG IC.BUS.NDNS.ZS SL.GDP.PCAP.EM.KD SL.EMP.WORK.ZS SL.EMP.SELF.ZS SL.EMP.VULN.ZS SL.EMP.TOTL.SP.ZS SL.EMP.1524.SP.ZS SL.UEM.TOTL.ZS SL.UEM.1524.ZS SL.TLF.CACT.ZS SL.TLF.ACTI.1524.ZS SL.AGR.EMPL.ZS SL.IND.EMPL.ZS SL.SRV.EMPL.ZS SL.EMP.INSV.ZS SL.UEM.NEET.ZS SL.TLF.TOTL.IN SL.TLF.TOTL.FE.ZS SE.XPD.TOTL.GD.ZS SE.XPD.TOTL.GB.ZS SE.XPD.PRIM.ZS SE.XPD.SECO.ZS SE.XPD.TERT.ZS SE.XPD.PRIM.PC.ZS SE.XPD.SECO.PC.ZS SE.XPD.TERT.PC.ZS SE.PRM.ENRR SE.SEC.ENRR SE.TER.ENRR SE.PRM.NENR SE.SEC.NENR SE.PRM.CMPT.ZS SE.SEC.CMPT.LO.ZS SE.SEC.PROG.ZS SE.ADT.LITR.ZS SE.ADT.1524.LT.ZS SE.PRM.ENRL.TC.ZS SE.SEC.ENRL.TC.ZS SE.PRM.REPT.ZS SE.PRM.PRIV.ZS SE.SEC.PRIV.ZS SE.PRM.UNER.ZS SE.PRM.TENR SE.SEC.TENR SE.PRM.ENRL SE.SEC.ENRL SE.TER.ENRL'.split()
keep+=list(a.index.unique('id')[a.index.unique('id').str.match(r'^(SL\.(?:EMP|UEM|TLF|AGR|IND|SRV)\..*\.(?:FE|MA)\.ZS|SE\.(?:PRM|SEC|TER)\..*\.(?:FE|MA)\.ZS)$')])
a=a[a.index.get_level_values('id').isin(keep)].stack().unstack('id')
add(a,'World Bank WDI 2026-12-18','wdi_')
b=pd.read_csv(root/'uis.csv.gz',dtype={'INDICATOR_ID':str},low_memory=False)
b=b.rename(columns={'COUNTRY_ID':'code','YEAR':'year','INDICATOR_ID':'id','VALUE':'value'})
clean=b.MAGNITUDE.isna()&b.QUALIFIER.isna()
s=b[clean&b.id.str.match(r'^(?:20062|20064|20070|25053|20162|20164|20170|25003|SAP\.(?:1|2|3|5T8)|(?:NERT|GER|OFST)\.(?:1|2|3|2T3|5T8)(?:\.[FM])?(?:\.CP)?)$')]
u=s.pivot(index=['code','year'],columns='id',values='value')
add(u,'UIS OPRI November 2026, blank qualifiers','uis_')
levels={}
for stage,age,roll,staff in zip(['primary','lower','upper','tertiary'],['1','2','3','5T8'],['20062','20064','20070','25053'],['20162','20164','20170','25003']):
    pop=u['SAP.'+age]
    pupils=u[roll].where(pop.gt(0))
    levels[stage+'_pupils']=log(pupils)
    levels[stage+'_age']=log(pop)
    levels[stage+'_gross']=100*pupils/pop
    levels[stage+'_teachers']=log(u[staff])
    levels[stage+'_pupils_per_teacher']=log(pupils/u[staff])
    if stage!='tertiary':
        for sex in ['','F','M']:
            k='NERT.'+age+('.'+sex if sex else '')+'.CP'
            levels[stage+'_net'+sex]=u[k]
levels=pd.DataFrame(levels)
add(levels,'UIS OPRI calculated from unflagged rolls and age denominators','school_')
print('Schools',len(levels),flush=True)
print('WDI',len(a.columns),flush=True)
print('Historical',[(c[0],c[2],c[3]) for c in ledger[:7]],flush=True)
# Use a national subset for the wide panel. The full labour records remain available by source.
pat=r'^(?:EMP_2EMP_SEX_(?:ECO|STE|OCU|AGE)_NB|EMP_2WAP_SEX_AGE_RT|UNE_2EAP_SEX_AGE_RT|EAP_2WAP_SEX_AGE_RT|(?:EMP|UNE|EAP|EIP)_(?:DWAP|DEAP|NEET)_SEX_EDU_RT|EAR_(?:EMTA|EHRA)_SEX_EDU_NB|EIP_NEET_SEX_AGE_RT|EMP_TEMP_SEX_(?:ECO|STE|AGE)_NB|GDP_.*_NOC_NB|POP_2WAP_SEX_AGE_NB)_'
pieces=[]
coverage={}
for b in pd.read_csv(root/'ilo_features.csv.gz',chunksize=300000):
    for key,g in b.groupby('id',sort=False):
        if key not in coverage:coverage[key]=[9999,0,0,set()]
        item=coverage[key]
        item[0]=min(item[0],g.year.min())
        item[1]=max(item[1],g.year.max())
        item[2]+=len(g)
        item[3].update(g.code.unique())
    sub=b[b.id.str.match(pat)&b.id.str.contains('YTHADULT|AGGREGATE|SECTOR|SKILL|ISIC4_[OP]_|NOC')]
    pieces.append(sub)
ilo=pd.concat(pieces,ignore_index=True)
d=ilo.pivot(index=['code','year'],columns='id',values='value')
add(d,'ILOSTAT national series with unique sources','ilo_')
pd.DataFrame([(k,*v[:3],len(v[3])) for k,v in coverage.items()],columns=['series','first','last','n','countries']).to_csv('ilo_series.csv',index=False)
data=pd.concat(blocks,axis=1).sort_index()
assert data.columns.is_unique
assert not data.index.duplicated().any()
data=data.dropna(how='all')
data.to_csv('panel.csv.gz',compression={'method':'gzip','compresslevel':3,'mtime':0},float_format='%.12g')
pd.DataFrame(ledger,columns=['series','source','first','last','n','countries']).to_csv('coverage.csv',index=False)
print(data.shape,data.index.get_level_values('year').min(), data.index.get_level_values('year').max(),len(d.columns),flush=True)
print(data.groupby(level='code').size().describe(),flush=True)
