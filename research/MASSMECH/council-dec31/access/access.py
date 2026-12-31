from pathlib import Path
from zipfile import ZipFile
from hashlib import sha256
import io
import pandas as pd
import numpy as np
from scipy import stats

results=[]
bound=[]
checks=[]
def digest(name,expected):
    assert sha256(Path(name).read_bytes()).hexdigest()==expected
def record(country,sample,item,n,estimate,se,df=np.inf,bandwidth=None,clusters=None):
    q=stats.t.ppf(.975,df)
    result=dict(country=country,sample=sample,item=item,n=n,bandwidth=bandwidth,clusters=clusters,
                effect=100*estimate,se=100*se,lo=100*(estimate-q*se),hi=100*(estimate+q*se),
                p=2*stats.t.sf(abs(estimate/se),df) if se>0 else np.nan)
    results.append(result)
def bounds(country,sample,e0,e1,c0,c1,band=None):
    valid=0<e0<=e1<=1 and 0<=c0<=e0 and 0<=c1<=e1
    lower=(max(0,c1-(e1-e0))-c0)/e0 if valid else np.nan
    upper=(min(c1,e0)-c0)/e0 if valid else np.nan
    bound.append(dict(country=country,sample=sample,bandwidth=band,early0=e0,early1=e1,late0=c0,late1=c1,
                      induced=e1-e0,late_gap=c1-c0,difference=c1-c0-(e1-e0),lower=lower,upper=upper))
def holm(d):
    p=d.p.dropna().sort_values()
    return (p*np.arange(len(p),0,-1)).cummax().clip(upper=1)

digest('aerdat4.sas7bdat','e8de7bcff7f2ee56c00d972481bbd15513fc2bb13c077fe7db70678614525f1e')
co=pd.read_sas('aerdat4.sas7bdat',encoding='latin-1')
frame=co.loc[co.BOG95ASD.eq(1)].copy()
d=frame.loc[frame.BOG95SMP.eq(1)&frame.TAB3SMPL.eq(1)].copy()
assert len(d)==1147 and len(frame)==2249 and d.ID.nunique()==len(d)
assert (d.FINISH8<=d.FINISH7).all() and (d.FINISH7<=d.FINISH6).all()
assert d[['VOUCH0','FINISH6','FINISH7','FINISH8','INSCHL','REPT','USNGSCH']].isin([0,1]).all().all()
assert not d.loc[d.USNGSCH.eq(1),'INSCHL'].eq(0).any()
z=pd.DataFrame(index=d.index)
z['finish6']=d.FINISH6
z['finish7']=d.FINISH7
z['finish8']=d.FINISH8
z['repeat']=d.REPT
z['private_start']=d.PRSCHA_1
z['private_now']=d.PRSCH_C
z['current_school']=d.INSCHL
z['scholarship']=d.USNGSCH
z['late_gap']=d.FINISH6-d.FINISH8
z['completion_minus_early']=-z.late_gap
for j,s in enumerate([1-d.FINISH6,d.FINISH6-d.FINISH7,d.FINISH7-d.FINISH8,d.FINISH8]):
    z['grade'+str(j+5)+'_no_repeat']=s*(1-d.REPT)
    z['grade'+str(j+5)+'_repeat']=s*d.REPT
for k in ['current_school','scholarship']:
    z['finish8_'+k]=d.FINISH8*z[k]
    z['finish8_without_'+k]=d.FINISH8*(1-z[k])
    z['below8_'+k]=(1-d.FINISH8)*z[k]
    z['below8_without_'+k]=(1-d.FINISH8)*(1-z[k])
assert (z.filter(regex='^grade').sum(axis=1)==1).all()
assert (z.grade8_no_repeat+z.grade8_repeat==z.finish8).all()
n=d.groupby('VOUCH0').size()
assert n.tolist()==[562,585]
coh=z.groupby(d.VOUCH0).sum()
coh.to_csv('colombia-outcomes.csv')
a0=z.groupby(d.VOUCH0).mean()
for item in z:
    value=a0.loc[1,item]-a0.loc[0,item]
    se=np.sqrt((a0[item].abs()*(1-a0[item].abs())/n).sum())
    if item!='late_gap':record('Colombia','Bogota1995',item,len(d),value,se)
bounds('Colombia','Bogota1995',a0.loc[0,'finish6'],a0.loc[1,'finish6'],a0.loc[0,'finish8'],a0.loc[1,'finish8'])
controls=['SVY','HSVISIT','DJAMUNDI','PHONE','AGE','SEX2','STRATAMS','DBOGOTA','D1993','D1995','D1997','SEX_MISS']
controls+=[f'STRATA{i}' for i in range(1,7)]+[f'DMONTH{i}' for i in range(1,13)]
X=np.column_stack([np.ones(len(d)),d.VOUCH0,d[controls]])
assert np.isfinite(X).all()
pinv=np.linalg.pinv(X)
b=pinv@z.to_numpy()
errors=z.to_numpy()-X@b
for j,k in enumerate(z.columns):
    se=np.sqrt(np.square(pinv[1,:]*errors[:,j]).sum())
    checks.append(dict(item=k,estimate=100*b[1,j],se=100*se))
pd.DataFrame(checks).to_csv('colombia-controls.csv',index=False)
contact=frame.groupby('VOUCH0').agg(attempted=('RESPONSE','size'),answered=('RESPONSE','sum'),complete=('TAB3SMPL','sum'))
contact.to_csv('colombia-contact.csv')
missing=[]
def attrition(country,group,counts,observed,total):
    m=total-observed
    for k in counts:
        c=counts[k]
        lo=c/total
        hi=(c+m)/total
        diff=(c/observed).loc[1]-(c/observed).loc[0]
        low=lo.loc[1]-hi.loc[0]
        high=hi.loc[1]-lo.loc[0]
        row=dict(country=country,sample=group,item=k,lower=low,upper=high,point=diff,lee_lo=np.nan,lee_hi=np.nan)
        if (observed/total).loc[1]>=(observed/total).loc[0]:
            kept=total.loc[1]*observed.loc[0]/total.loc[0]
            row['lee_lo']=max(0,c.loc[1]-(observed.loc[1]-kept))/kept-c.loc[0]/observed.loc[0]
            row['lee_hi']=min(kept,c.loc[1])/kept-c.loc[0]/observed.loc[0]
        missing.append(row)
attrition('Colombia','Bogota1995',coh[['finish6','finish7','finish8','late_gap','grade8_no_repeat','grade8_repeat']],n,contact.attempted)

digest('kenya.zip','2ee715681dfaf45ce29e882403c5600a5611e6a82f4e513ecd685681a3fb5f79')
with ZipFile('kenya.zip') as archive:
    d=pd.read_stata(io.BytesIO(archive.read('ozier2018JHRv1_1/dta/ozier_jhr_rep_data_v1_1.dta')),convert_categoricals=False)
samples={'all':d.rkcpe.notna(),'older_men':d.female.eq(0)&d.psdp_std98.gt(5),
         'women18':d.female.eq(1)&d.age_at_klps2_approximate.ge(18),'all18':d.age_at_klps2_approximate.ge(18)}
for label,mask in samples.items():
    for band in [80,60,40]:
        s=d.loc[mask & d.rkcpe.astype(float).abs().lt(band/100)].copy()
        assert s[['anysecondary','finishsecondary','postsecondary','attending_school_klps2']].notna().all().all()
        assert (s.postsecondary<=s.finishsecondary).all() and (s.finishsecondary<=s.anysecondary).all()
        assert (s.passrkcpe==s.rkcpe.ge(0)).all()
        x=np.column_stack([np.ones(len(s)),s.passrkcpe,s.rkcpe,s.rkcpe*s.passrkcpe]).astype(float)
        y=pd.DataFrame({'any_secondary':s.anysecondary,'completion':s.finishsecondary,
             'completion_minus_early':s.finishsecondary-s.anysecondary,'exact_12':s.finishsecondary-s.postsecondary,
             'postsecondary':s.postsecondary,'still_attending':s.attending_school_klps2})
        b=np.linalg.lstsq(x,y,rcond=None)[0]
        errors=y.to_numpy()-x@b
        influence=errors*(np.linalg.pinv(x)[1,:])[:,None]
        scores=pd.DataFrame(influence).groupby(s.rkcpe.to_numpy()).sum().to_numpy()
        groups=len(scores)
        var=(scores**2).sum(axis=0)*(groups/(groups-1))*((len(s)-1)/(len(s)-x.shape[1]))
        for j,k in enumerate(y.columns):
            record('Kenya',label,k,len(s),b[1,j],np.sqrt(var[j]),groups-1,band,groups)
        bounds('Kenya',label,b[0,0],b[0,0]+b[1,0],b[0,1],b[0,1]+b[1,1],band)

# 3ie report 42, Table F2 at the five-year follow-up.
gh=[('female',1,323,.780,.576,333),('female',0,677,.446,.244,701),
    ('male',1,330,.927,.706,345),('male',0,650,.569,.323,671)]
def recover(n,rate):
    candidates=[i for i in range(n+1) if abs(i/n-rate)<.0005]
    assert len(candidates)==1
    return candidates[0]
tab=[]
for sex,offer,n,e,c,total in gh:
    early=recover(n,e)
    late=recover(n,c)
    tab.append(dict(sex=sex,offer=offer,n=n,eligible=total,early=early,late=late,late_gap=early-late))
ght=pd.DataFrame(tab)
ght.to_csv('ghana-counts.csv',index=False)
for sex in ['female','male','all']:
    data=ght if sex=='all' else ght.loc[ght.sex.eq(sex)]
    a=data.groupby('offer')[['n','eligible','early','late','late_gap']].sum()
    fractions=a[['early','late','late_gap']].div(a.n,axis=0)
    for name in ['early','late','late_gap']:
        rate=fractions[name]
        se=np.sqrt((rate*(1-rate)/a.n).sum())
        item=name if name!='late_gap' else 'completion_minus_early'
        val=(rate.loc[1]-rate.loc[0])*(1 if name!='late_gap' else -1)
        record('Ghana',sex,item,a.n.sum(),val,se)
    bounds('Ghana',sex,*fractions.early,*fractions.late)
    attrition('Ghana',sex,a[['early','late','late_gap']],a.n,a.eligible)
attrition('Ghana','all_assigned',a[['early','late','late_gap']],a.n,pd.Series({0:1382,1:682}))
pd.DataFrame(missing).to_csv('missing.csv',index=False)
pd.DataFrame(bound).to_csv('bounds.csv',index=False)
r=pd.DataFrame(results)
r['holm_joint']=holm(r)
for country,g in r.groupby('country'):r.loc[g.index,'holm_country']=holm(g)
r.to_csv('estimates.csv',index=False)
print('Tests',r.p.count(),'joint rejections',r.holm_joint.lt(.05).sum())
print(r.loc[r.item.eq('completion_minus_early'),['country','sample','bandwidth','effect','lo','hi','holm_joint']].round(3).to_string(index=False))
