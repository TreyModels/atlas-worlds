import numpy as np
import pandas as pd
from pathlib import Path
from scipy.stats import t, false_discovery_control

p=pd.read_csv('panel.csv.gz').sort_values(['country','year'])
u=pd.read_csv('units.csv').set_index('variable').unit
if not Path('income.csv').exists():
    wide=Path.home()/'overnight-research-local/upper-secondary-mechanisms-dec26/wide_apr2026.csv'
    pd.read_csv(wide,encoding='latin1',usecols=['iso_code','income_group']).dropna().drop_duplicates().to_csv('income.csv',index=False)
income=pd.read_csv('income.csv').set_index('iso_code').income_group
p['group']=p.country.map(income)
p['lmic']=p.group.isin(['Low income countries','Lower middle income countries','Upper middle income countries'])
p['low']=p.group.eq('Low income countries')
assert p.groupby('country').year.diff().dropna().eq(1).all()
assert p.groupby('country').size().eq(27).all()
n=p.country.nunique()
names=u.index.to_numpy()
g=p.groupby('country')
a=p[names].to_numpy()
b=g[names].shift(-3).to_numpy()
past=g[names].shift(3).to_numpy()
future=g[names].shift(-6).to_numpy()
# Exclude changes across school structure breaks for the relevant stage.
s=pd.read_csv('structure.csv') if Path('structure.csv').exists() else None
if s is None:
    root=Path.home()/'code/atlas-wt-massmech-dec30/research/MASSMECH'
    s=pd.read_csv(root/'trajectories/data/school_structure.csv.gz')
    s.to_csv('structure.csv',index=False)
for stage in ['primary','lower','upper']:
    d=s[s.stage==stage].set_index(['code','year']).reindex(pd.MultiIndex.from_frame(p[['country','year']]))
    valid=d.groupby(level=0)[['entry','duration']].transform(lambda z:z.rolling(4).std().shift(-3)).eq(0).all(axis=1).to_numpy()
    for j,name in enumerate(names):
        if name.startswith(stage+'_') and name.split('_',1)[1] in ['pupils','gross','teachers','age','teachers_per_child','pupils_per_teacher','private','entry_pool','nonrepeat','repeat','repeater_count','grade1_loss','grade1_size','grade1_repeat']:
            b[~valid,j]=np.nan
            past[~np.roll(valid,3),j]=np.nan
            future[~np.roll(valid,-3),j]=np.nan
# The rolling checks refer to the three-year interval being measured.
# For later changes, require that the intermediate level is available.
delta=b-a
before=a-past
after=future-b
def contrasts():
    for j,k in enumerate(names):
        d=delta[:,j]
        if k=='foreign_real':continue
        if k in ['aid','aid_net']:
            valid=(a[:,j]>0)&(b[:,j]>0)
        else:valid=np.isfinite(d)
        direction=-1 if k in ['fertility','farm','primary_non_survival','primary_grade1_loss','lower_general_grade1_loss'] else 1
        yield k,valid&(direction*d>0),valid&(direction*d<=0),k,'fall' if direction<0 else 'rise'
        if k in ['foreign_share','aid','aid_net']:
            x,y=a[:,j],b[:,j]
            yield k+'_positive',(x>0)&(y>0),(x==0)&(y==0),k,'positive vs zero both ends'
            yield k+'_start',(x==0)&(y>0),(x==0)&(y==0),k,'start vs zero'
            yield k+'_stop',(x>0)&(y==0),(x>0)&(y>0),k,'stop vs positive'
        if k.endswith('_budget') or k.endswith('_budget_pc'):
            yield k+'_5',d>=100*np.log(1.05),d<=0,k,'at least 5% vs flat or down'
        if k.endswith('_gross') or k.endswith('_completion'):
            yield k+'_3',d>=3,d<=0,k,'at least 3 pp vs flat or down'
        if k.endswith('_teachers'):
            yield k+'_5',d>=100*np.log(1.05),d<=0,k,'at least 5% vs flat or down'
        if k in ['farm','urban','wage_emp','fertility']:
            size=.3 if k=='fertility' else 2
            yield k+'_large',d*direction>=size,d*direction<=0,k,'change of at least '+str(size)+' vs flat or opposite'
        if k in ['aid','aid_net']:
            yield k+'_20',(b[:,j]>=1.2*a[:,j])&valid,(b[:,j]<=.8*a[:,j])&valid,k,'at least 20% rise vs fall'
def estimate(x,treated,control,base,rule,design,scope,pre,post,groups,keep):
    valid=np.isfinite(pre)&np.isfinite(post)
    T=valid&(treated&keep)[:,None]
    C=valid&(control&keep)[:,None]
    # Use only calendar cells containing both groups, outcome by outcome.
    def totals(v):
        return np.stack([v[idx].sum(axis=0) for idx in groups])
    def spread(v):
        return v[keys]
    keys=np.zeros(len(p),int)
    for i,idx in enumerate(groups):keys[idx]=i
    common=spread((totals(T)>0)&(totals(C)>0))
    T &= common
    C &= common
    periods=T.reshape(n,27,-1).sum(1)
    nt=(periods>0).sum(0)
    nc=(C.reshape(n,27,-1).sum(1)>0).sum(0)
    eligible=(nt>=5)&(nc>=5)&(names!=base)
    if not eligible.any():return []
    T,C,pre,post,periods=[v[...,eligible] for v in [T,C,pre,post,periods]]
    nt,nc=nt[eligible],nc[eligible]
    tw=T/np.repeat(np.maximum(periods,1),27,axis=0)/nt
    ct=totals(C)
    cw=C*spread(totals(tw)/np.maximum(ct,1))
    pre=np.nan_to_num(pre)
    post=np.nan_to_num(post)
    def avg(v,w):return (v*w).sum(0)
    tp,cp=avg(pre,tw),avg(pre,cw)
    tq,cq=avg(post,tw),avg(post,cw)
    gap=tq-cq-tp+cp
    change=post-pre
    ref=spread(totals(C*change)/np.maximum(ct,1))
    scores=tw*(change-ref-gap)-cw*(change-ref)
    score=scores.reshape(n,27,-1).sum(1)
    clusters=((T|C).reshape(n,27,-1).any(1)).sum(0)
    se=np.sqrt((score**2).sum(0)*clusters/(clusters-1))
    critical=t.ppf(.975,clusters-1)
    prob=2*t.sf(np.abs(gap)/np.where(se>1e-10,se,np.nan),clusters-1)
    out=pd.DataFrame(dict(exposure=x,source=base,rule=rule,outcome=names[eligible],design=design,scope=scope,
        treated=nt,controls=nc,clusters=clusters,events=T.sum(0),comparisons=C.sum(0),treated_pre=tp,control_pre=cp,
        treated_post=tq,control_post=cq,pre_gap=tp-cp,post_gap=tq-cq,did=gap,lo=gap-critical*se,hi=gap+critical*se,p=prob))
    out['unit']=out.outcome.map(u)
    return [out]
def run():
    result=[]
    specs=[('concurrent','all',a,b),('growth','all',before,after),('concurrent','LMIC',a,b),('growth','LMIC',before,after),
           ('concurrent','region',a,b),('growth','region',before,after),('concurrent','low',a,b),
           ('prior','all',past,a),('later','all',b,future)]
    conditions=list(contrasts())
    for design,scope,pre,post in specs:
        keep=np.ones(len(p),bool) if scope in ['all','region'] else p[scope.lower()].to_numpy()
        keys=['year','region'] if scope=='region' else ['year']
        groups=list(p.groupby(keys).indices.values())
        for x,treated,control,base,rule in conditions:
            if not (treated&keep).any() or not (control&keep).any():continue
            result.extend(estimate(x,treated,control,base,rule,design,scope,pre,post,groups,keep))
        print(design,scope,sum(len(i) for i in result),flush=True)
    df=pd.concat(result,ignore_index=True)
    df['q']=np.nan
    df['holm']=np.nan
    for _,d in df.dropna(subset=['p']).groupby(['design','scope']):
        df.loc[d.index,'q']=false_discovery_control(d.p,method='bh')
        h=d.sort_values('p')
        df.loc[h.index,'holm']=np.minimum(1,np.maximum.accumulate(h.p.to_numpy()*np.arange(len(h),0,-1)))
    assert np.allclose(df.did,df.post_gap-df.pre_gap)
    df.to_csv('matrix.csv.gz',index=False,float_format='%.8g')
    pd.DataFrame([dict(exposure=x,rule=rule,treated=p.country[tr].nunique(),controls=p.country[co].nunique(),events=tr.sum(),comparisons=co.sum()) for x,tr,co,base,rule in conditions]).to_csv('coverage.csv',index=False)
if __name__=='__main__':run()
