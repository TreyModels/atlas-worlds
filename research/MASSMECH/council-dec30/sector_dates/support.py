"""Availability only. Do not compute any onset or compare movements in this step."""
from pathlib import Path
from hashlib import sha256
import sys,io,zipfile
import pandas as pd
def read(source):
    def get(file,digest):
        blob=(source/file).read_bytes()
        assert sha256(blob).hexdigest()==digest,file
        return blob
    panel=get('long_run_panel.csv','cd30d7ea7beb77b63de092c53f9b143065b94651f1ac95535ac70eebb3280f2d')
    archive=get('ggdc_10sd_2014.zip','061a076739d36d14d089ffa31178ac7894925ebf886e40746323893d702279a7')
    with zipfile.ZipFile(io.BytesIO(archive)) as z:
        sector=z.read('10SD_jan15.dta')
    assert sha256(sector).hexdigest()=='7447311a9a9a968a9456b4028cf18c75210c20c374647f31d17b6978ccf00bb8'
    df=pd.read_stata(io.BytesIO(sector))
    p=pd.read_csv(io.BytesIO(panel),usecols=['iso3','year','mean_years_schooling']).dropna()
    assert not p.duplicated(['iso3','year']).any()
    assert not df.duplicated(['Country','Variable','Year']).any()
    return df,p
if __name__=='__main__':
    d,p=read(Path(sys.argv[1]))
    ok=d[d.AGR.notna() & (d.SUM>0)]
    print('Systems with an agricultural sector and positive total by measure')
    print(ok.groupby('Variable').Country.nunique().to_string())
    has=ok.pivot(index=['Country','Year'],columns='Variable',values='SUM').notna()
    has=has.loc[has.index.isin(pd.MultiIndex.from_frame(p[['iso3','year']])) & (has.index.get_level_values('Year')%5==0)]
    for keys in [['EMP','VA'],['EMP','VA','VA_Q05']]:
        dates=has[has[keys].all(axis=1)].reset_index().groupby('Country').Year.apply(set)
        print('Measures',keys,'on school grid with both endpoints')
        yrs={k:{y for y in ys if y+10 in ys} for k,ys in dates.items()}
        print('Systems with at least n candidate decades',[(n,sum(len(v)>=n for v in yrs.values())) for n in (1,2,3,4,5,6,7)])
        print('Each year and number covered',[(y,sum(y in v for v in yrs.values())) for y in sorted(set().union(*yrs.values()))])
    print('Above, unaltered codes. Below, map MOR (GGDC Morocco) to MAR.')
    assert 'MAR' not in set(d.Country) and 'MOR' not in set(p.iso3)
    ok=ok.copy()
    ok['Country']=ok.Country.replace({'MOR':'MAR'})
    common=ok.pivot(index=['Country','Year'],columns='Variable',values='SUM').notna()
    common=common.loc[common.index.isin(pd.MultiIndex.from_frame(p[['iso3','year']]))]
    common=common[common[['EMP','VA','VA_Q05']].all(axis=1)].reset_index().groupby('Country').Year.apply(set)
    for lo,hi in [(1970,2005),(1975,2005),(1980,2000)]:
        print('Every fifth year',lo,hi,sum(set(range(lo,hi+1,5))<=v for v in common))
