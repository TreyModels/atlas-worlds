from pathlib import Path
import numpy as np,pandas as pd
from scipy.stats import t
from scipy.special import logit
from zipfile import ZipFile
R=Path.home()/'code/atlas-wt-massmech-dec30/research/MASSMECH'
data=Path.home()/'overnight-research-local/upper-secondary-mechanisms-dec26/wide_apr2026.csv'
stages={'primary':'comp_prim_1524','lower':'comp_lowsec_1524','upper':'comp_upsec_2029','tertiary':'comp_higher_4yrs_2529'}
v=pd.read_csv(data,encoding='latin1',usecols=['survey','iso_code','year','wealth','category']+[k+x for k in stages.values() for x in ['_m','_no']],low_memory=False)
v=v.query("category=='Wealth' and survey in ['DHS','MICS']").copy()
v['q']=v.wealth.str[-1].astype(int)
v=v.drop_duplicates(['survey','iso_code','year','q'],keep=False)
p=pd.read_csv('policy.csv')
a=pd.read_csv(R/'council-dec30/guarantees/windows.csv').query("level=='1T3' and common=='ok'")
b=pd.read_csv(R/'council-dec30/guarantees/reports.csv').query("edition=='nov' and id.str.endswith('1T3')",engine='python')
b['id']=b.id.str.split('.').str[2]
b=b.pivot(index=['code','year'],columns='id',values='value').reset_index().merge(a[['code','t']],left_on=['code','year'],right_on=['code','t'])
out=[]
for stage,col in stages.items():
    z=v[(v[col+'_no']>=50)&v[col+'_m'].between(0,1)].copy()
    z['rate']=100*z[col+'_m']
    z['odds']=logit((z[col+'_m']*z[col+'_no']+.5)/(z[col+'_no']+1))
    for (code,program),g in z.groupby(['iso_code','survey']):
        d=g.pivot(index='year',columns='q',values=['rate','odds']).dropna().sort_index()
        years=d.index.astype(int)
        for i,j in zip(years,years[1:]):
            if j-i>10 or j-i<2:continue
            h=b[(b.code==code)&b.year.between(i,j)]
            if len(h)!=j-i+1 or h[['COMP','FREE']].min().min()<=0:continue
            change=h[['COMP','FREE']].diff().iloc[1:]
            if (change<0).any().any():continue
            for scale in ['rate','odds']:
                y=d[scale]
                for q in [1,2,3,4]:
                    gap=y.loc[j,q]-y.loc[j,5]-y.loc[i,q]+y.loc[i,5]
                    out.append(dict(code=code,program=program,stage=stage,first=i,last=j,years=j-i,scale=scale,quintile=q,gap_change=gap,annual_gap=gap/(j-i),initial_gap=y.loc[i,q]-y.loc[i,5],comp=change.COMP.sum(),free=change.FREE.sum()))
f=pd.DataFrame(out)
f.to_csv('survey_gaps.csv',index=False)
print(f.query("quintile==1 and scale=='rate'").groupby(['stage',f.comp.gt(0),f.free.gt(0)]).code.agg(['size','nunique']))
# Compare each quintile with the richest within a survey programme and same decade.
rows=[]
for (stage,scale,q),g in f.groupby(['stage','scale','quintile']):
    for policy in ['comp','free']:
        h=g.copy()
        h['treated']=h[policy]>0
        h['decade']=h['first']//10
        h['matched']=h.groupby(['program','decade']).treated.transform('nunique')==2
        h=h[h.matched]
        if h.empty:continue
        h['delta']=h.annual_gap-h.groupby(['program','decade']).annual_gap.transform('mean')
        h['w']=1/h.groupby('code').code.transform('size')
        X=pd.get_dummies(h[['program','decade']].astype(str).agg('_'.join,axis=1),dtype=float)
        X['treated']=h.treated.astype(float)
        X['initial_gap']=h.initial_gap
        v=X.to_numpy()*np.sqrt(h.w.to_numpy())[:,None]
        y=h.annual_gap.to_numpy()*np.sqrt(h.w.to_numpy())
        m=np.linalg.pinv(v)
        beta=m@y
        scores=pd.Series(m[-2]*(y-v@beta)).groupby(h.code.to_numpy()).sum()
        n=h[h.treated].code.nunique()
        if n>=8:
            se=np.sqrt((scores**2).sum()*len(scores)/(len(scores)-1))
            ci=t.ppf(.975,n-1)*se
        else:ci=np.nan
        rows.append(dict(stage=stage,scale=scale,quintile=q,policy=policy,treated=n,controls=h[~h.treated].code.nunique(),estimate=beta[-2],lo=beta[-2]-ci,hi=beta[-2]+ci))
pd.DataFrame(rows).to_csv('survey_did.csv',index=False)
