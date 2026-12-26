"""Compare both lead directions on an identical country/time sample per pair."""
from pathlib import Path
from zipfile import ZipFile
import sys
import numpy as np
import pandas as pd
from scipy.stats import t
from analysis import extract, save

raw, pack = map(Path,sys.argv[1:3])
eco = raw/'global-goals-dec26'
e = pd.read_csv(pack/'09_relations/raw/eci_growth_proj_rankings.csv').query('in_rankings == True')
econ = {k:e.pivot(index='country_iso3_code',columns='year',values=k) for k in ['eci_sitc','eci_hs92']}
gdp = pd.read_csv(next((raw/'historical/anchors').glob('gdp-per-capita-maddison*.csv'))).dropna(subset=['Code'])
econ['log_real_gdp_pc'] = np.log(gdp.pivot(index='Code',columns='Year',values='GDP per capita').where(lambda x:x>0))
for k in ['GC.TAX.TOTL.GD.ZS','SL.EMP.WORK.ZS','IC.BUS.NDNS.ZS']:
    with ZipFile(eco/(k+'.zip')) as z:
        f=pd.read_csv(z.open(next(n for n in z.namelist() if n.startswith('API_'))),skiprows=4)
    v=f.set_index('Country Code').filter(regex=r'^\d{4}$')
    v.columns=v.columns.astype(int)
    econ[k]=v
econ['log_implied_real_tax_pc'] = econ['log_real_gdp_pc'] + np.log(econ['GC.TAX.TOTL.GD.ZS'].where(lambda x:x>0)/100)
i=pd.read_csv(eco/'informal.csv.gz').query("sex=='SEX_T' and classif1=='ECO_SECTOR_TOTAL' and time<=2024")
i=i[i.source.str.startswith(('BA:','BB:')) & i.obs_status.isna()].copy()
i['formal_share']=100-i.obs_value
# Keep each survey source separate across all three dates and allow one observation per country/origin.
informal=i.pivot(index=['ref_area','source'],columns='time',values='formal_share')
c=extract(raw/'comparative-transitions-dec26/sdg202611.zip','SDG_DATA_NATIONAL.csv',
          [f'CR.MOD.{j}' for j in (1,2,3)]+['GER.5T8'])
school={s:c[s] for s in c.columns.levels[0]}
hist=pd.read_stata(raw/'education-onset/history/LeeLee_v1.dta',convert_categoricals=False).query("sex=='MF'")
codes=pd.read_csv(raw/'education-onset/history/episodes.csv')[['country','code']].drop_duplicates()
hist=hist.merge(codes,on='country',validate='many_to_one')
rows=[]
def collect(schooling,outcome,years,lag,horizon=None):
    obs=[]
    for y in years:
        ys=[y-lag,y,y+(horizon or lag)]
        a=schooling.reindex(columns=ys).dropna()
        b=outcome.reindex(columns=ys).dropna()
        if isinstance(b.index,pd.MultiIndex):
            b=b.sort_index().groupby(level=0).first()
        a.columns=['s0','s1','s2']
        b.columns=['e0','e1','e2']
        obs.append(a.join(b,how='inner').assign(year=y))
    d=pd.concat(obs)
    d.index.name='code'
    return d.reset_index()

def fit(d,sname,ename,lag,period,horizon=None):
    for a,b in [('s','e'),('e','s')]:
        for mode in ['year','country_year']:
            sample=d.copy()
            if mode=='country_year':
                sample=sample[sample.groupby('code').code.transform('size')>=2]
            row=dict(school=sname,economy=ename,direction=a+'_to_'+b,lag=lag,forward_years=horizon or lag,period=period,controls=mode,n=len(sample),
                     countries=sample.code.nunique(),first_origin=sample.year.min(),last_origin=sample.year.max())
            if row['countries']<15 or len(sample)<45:
                rows.append(row);continue
            # Partial association of prior A growth with later B growth, conditional on
            # prior B growth and starting levels of both. Remove common period shocks.
            u=sample[a+'1']-sample[a+'0']
            v=sample[b+'2']-sample[b+'1']
            factors=['year']+(['code'] if mode=='country_year' else [])
            fixed=pd.get_dummies(sample[factors].astype(str),drop_first=True,dtype=float)
            extras=sample.filter(regex='^gdp_control_')
            z=np.column_stack([np.ones(len(u)),sample[b+'1']-sample[b+'0'],sample[a+'0'],sample[b+'0'],extras,fixed])
            residual=np.column_stack([u,v])-z@np.linalg.lstsq(z,np.column_stack([u,v]),rcond=None)[0]
            x,y=residual.T
            if np.linalg.norm(x)<1e-8 or np.linalg.norm(y)<1e-8:rows.append(row);continue
            x=x/np.linalg.norm(x);y=y/np.linalg.norm(y)
            beta=x@y
            scores=pd.Series(x*(y-beta*x)).groupby(sample.code.to_numpy()).sum()
            n,g=len(x),len(scores)
            df=n-np.linalg.matrix_rank(z)-1
            if df<=0:rows.append(row);continue
            se=np.linalg.norm(scores)*np.sqrt(g/(g-1)*(n-1)/df)
            margin=t.ppf(.975,g-1)*se
            rows.append(dict(**row,r=beta,low=beta-margin,high=beta+margin))
for sname,s in school.items():
    for ename,econ_panel in {**econ,'formal_employment_survey':informal}.items():
        for lag in [3,5]:
            d=collect(s,econ_panel,range(1995+lag,2025-lag,lag),lag)
            fit(d,sname,ename,lag,'1995-2024')
            if ename in ('formal_employment_survey','IC.BUS.NDNS.ZS','GC.TAX.TOTL.GD.ZS','eci_sitc'):
                annual=collect(s,econ_panel,range(1995+lag,2025-lag),lag)
                fit(annual,sname,ename,lag,'annual_origins_1995-2024')
        if ename in ('eci_sitc','eci_hs92','log_real_gdp_pc','GC.TAX.TOTL.GD.ZS','log_implied_real_tax_pc','SL.EMP.WORK.ZS'):
            longer=collect(s,econ_panel,range(2000,2015),5,10)
            fit(longer,sname,ename,5,'annual_origins_10y_followup',10)
            fit(longer[longer.year.mod(5).eq(0)],sname,ename,5,'5y_origins_10y_followup',10)
            if ename.startswith('eci_'):
                adj=longer.copy()
                gp=econ['log_real_gdp_pc'].stack()
                past=pd.MultiIndex.from_arrays([adj.code,adj.year-5])
                now=pd.MultiIndex.from_arrays([adj.code,adj.year])
                adj['gdp_control_initial']=gp.reindex(past).to_numpy()
                adj['gdp_control_growth']=gp.reindex(now).to_numpy()-adj.gdp_control_initial
                adj=adj.dropna()
                fit(adj.drop(columns=['gdp_control_initial','gdp_control_growth']),sname,ename,5,'10y_prior_GDP_same_sample',10)
                fit(adj,sname,ename,5,'10y_followup_prior_GDP_controls',10)
for sname in ['pri','sec','ter']:
    s=hist.pivot(index='code',columns='year',values=sname)
    for lag in [5,10]:
        d=collect(s,econ['log_real_gdp_pc'],range(1950+lag,2011-lag,lag),lag)
        fit(d,sname,'log_real_gdp_pc',lag,'1950-2010')
    for horizon in [15,25]:
        d=collect(s,econ['log_real_gdp_pc'],range(1955,2011-horizon,5),5,horizon)
        fit(d,sname,'log_real_gdp_pc',5,'historical_long_followup',horizon)
        if sname=='pri':
            for limit in [50,80,90]:
                fit(d[d.s0<limit],sname,'log_real_gdp_pc',5,f'historical_primary_below_{limit}',horizon)
    for horizon in [10,25]:
        early=collect(s,econ['log_real_gdp_pc'],range(1875,1951-horizon,5),5,horizon)
        fit(early,sname,'log_real_gdp_pc',5,'historical_1870_1950',horizon)
att=pd.read_csv(Path(__file__).resolve().parent.parent/'comparative-transitions-dec26/age25_29_country_panel.csv').query("sex=='MF'")
for name in ['primary_or_higher','secondary_or_higher','completed_tertiary']:
    panel=att.pivot(index='WBcode',columns='year',values=name)
    for h in [5,15,25]:
        # School survey stocks end in 2010. Reverse samples must observe future schooling too.
        for economic in ['log_real_gdp_pc','eci_sitc','GC.TAX.TOTL.GD.ZS']:
            d=collect(panel,econ[economic],range(1955,2011-h,5),5,h)
            fit(d,'age25_29_'+name,economic,5,'historical_attainment',h)
save(rows,'economic_directions.csv')
