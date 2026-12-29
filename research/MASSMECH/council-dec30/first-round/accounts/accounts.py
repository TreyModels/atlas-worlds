"""Foreign financing shown in EFW 2024, BOOST annual national accounts."""
from pathlib import Path
import sys, hashlib, json, io, zipfile
import pandas as pd
import numpy as np
D=Path(__file__).resolve().parent
cols=['code','year','countryname','b_total_expend','b_total_expend_foreign','b_educ','b_educ_foreign']
def extract(src):
    def read(file,sha):
        a=(src/file).read_bytes()
        assert hashlib.sha256(a).hexdigest()==sha
        return a
    codes={x['id'] for x in json.loads(read('countries.json','c9acf3932785191a649cbc04c3056af4cf64a236e5c3b49d49be25ddb0440bce'))[1] if x['region']['id']!='NA'}
    raw=read('efw.zip','19176a7c67a441fa8b1500dbfcd6c96fce48f8da70186101cfc3bed15928e93c')
    with zipfile.ZipFile(io.BytesIO(raw)) as z:
        v=pd.read_stata(io.BytesIO(z.read('EFW2024_1021/efwdatabase_full.dta')),convert_categoricals=False)
    x=v.rename(columns={'iso3':'code'})
    x=x[x.code.isin(codes)&x.year.notna()][cols].copy()
    x.year=x.year.astype(int)
    x.sort_values(['code','year']).to_csv(D/'national.csv',index=False,float_format='%.17g')
def summarize(x):
    x=x.copy()
    assert not x.duplicated(['code','year']).any()
    for key,f in [('gov','b_total_expend'),('edu','b_educ')]:
        tot=x[f]
        ext=x[f+'_foreign']
        ok=(tot>0)&(ext>=0)&(ext<=tot)
        x[key+'_status']=np.select([tot.isna()|ext.isna(),~ok,ext==0],['missing','invalid','zero'],'positive')
        x[key]=(100*ext/tot).where(ok)
    G,F,E,A=[x[k] for k in cols[3:]]
    x['common']=x.edu.notna()&x.gov.notna()
    x['nested']=x.common&(E<=G*1.000001)&(A<=F*1.000001)&(E-A<=(G-F)*1.000001)
    x['rest']=(100*(F-A)/(G-E)).where(x.nested&(G>E))
    x['difference']=x.edu-x.rest
    x['zero_only']=x.groupby('code').edu.transform('max').eq(0)
    x['years_common']=x.common.groupby(x.code).transform('sum')
    x.to_csv(D/'audit.csv',index=False,float_format='%.12g')
    out=[];hist=[]
    sets={'reported':pd.Series(True,index=x.index),'common':x.common,'nested':x.nested,
          'at_least_five':x.common&(x.years_common>=5),'since_2015':x.common&(x.year>=2015),
          'positive_history':x.common&x.groupby('code').edu.transform('max').gt(0),
          'strict_five':x.nested&(x.nested.groupby(x.code).transform('sum')>=5),
          'strict_since_2015':x.nested&(x.year>=2015),
          'strict_positive':x.nested&x.groupby('code').edu.transform('max').gt(0)}
    for label,mask in sets.items():
        for k in ['edu','gov','rest','difference']:
            if k in ('rest','difference') and label in ('reported','common'):continue
            v=x[mask&x[k].notna()]
            h=v.groupby('code')[k].agg(['size','min','median','max']).reset_index()
            h['first']=v.groupby('code').year.min().values
            h['last']=v.groupby('code').year.max().values
            hist.append(h.assign(sample=label,measure=k))
            out.append(dict(sample=label,measure=k,systems=len(h),rows=len(v),start=v.year.min(),end=v.year.max(),
                            q25=h['median'].quantile(.25),median=h['median'].median(),q75=h['median'].quantile(.75),
                            **{'at_least_'+str(j):(h['median']>=j).sum() for j in (5,10,25,50)},
                            ever10=(h['max']>=10).sum(),above_zero=(h['median']>0).sum(),zeros_only=((h['min']==0)&(h['max']==0)).sum()))
    a=pd.DataFrame(out)
    a.to_csv(D/'summary.csv',index=False,float_format='%.12g')
    pd.concat(hist,ignore_index=True).to_csv(D/'by_country.csv',index=False,float_format='%.12g')
    print(a[a['sample'].isin(['reported','common','nested','strict_five','strict_positive','strict_since_2015'])].round(3).to_string(index=False))
    print(x.groupby(['gov_status','edu_status']).size())
    print('Common non-nested',sum(x.common&~x.nested))
if __name__=='__main__':
    if len(sys.argv)>1: extract(Path(sys.argv[1]))
    summarize(pd.read_csv(D/'national.csv',float_precision='round_trip'))
