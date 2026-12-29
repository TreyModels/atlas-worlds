"""Replay PROTOCOL.md using only the packaged aggregate inputs."""
import os
for name in ['OPENBLAS_NUM_THREADS','OMP_NUM_THREADS','MKL_NUM_THREADS','VECLIB_MAXIMUM_THREADS','NUMEXPR_NUM_THREADS']:
    os.environ[name]='1'
from pathlib import Path
import hashlib
import numpy as np
import pandas as pd
os.chdir(Path(__file__).resolve().parent)
out=Path('scores')
out.mkdir(exist_ok=True)
def save(table,name):
    table.to_csv(out/(name+'.csv'),index=False,float_format='%.12g')
def load(name,digest):
    path=Path('inputs')/name
    assert hashlib.sha256(path.read_bytes()).hexdigest()==digest
    return pd.read_csv(path)

# Only explicit endpoints, even in the presence of calendar gaps.
source=load('source.csv.gz','bc915083409ef34f95cb8e835617bfd985b4b4082523f76094316ddf24be1774')
source=source.set_index(['code','year'])
assert source.index.is_unique
def past(s,k):
    q=s.copy()
    q.index=pd.MultiIndex.from_arrays([s.index.get_level_values(0),s.index.get_level_values(1)+k])
    return q.reindex(s.index)
def change(s,k=5):
    return s-past(s,k)
P=np.log(source.where(source>0))
y=P.lower_roll
e=P.primary_age+P.primary_intake-np.log(100)
features=pd.DataFrame(dict(level=y,recent=change(y,1),long=change(y),school=change(P.lower_age),
    age=change(P.primary_age),target=past(y,-1)-y,annual=change(e,1),latest=e,
    ratio=change(P.primary_intake),intake=change(e),lag1=past(change(e),1),lag2=past(change(e),2)))
folds={c:i%5 for i,c in enumerate(sorted(features.index.get_level_values(0).unique()))}
features=features.reset_index()
features['fold']=features.code.map(folds)
base=['level','recent','long','school','age']
def predict(train,test,names,ols):
    x=train[names].to_numpy()
    t=test[names].to_numpy()
    mu=x.mean(axis=0)
    sd=x.std(axis=0)
    sd[sd==0]=1
    x=(x-mu)/sd
    a=train.target.to_numpy()
    b=np.linalg.lstsq(x,a-a.mean(),rcond=None)[0] if ols else np.linalg.solve(x.T@x+np.eye(len(names)),x.T@(a-a.mean()))
    return np.exp(test.level.to_numpy()+a.mean()+((t-mu)/sd)@b)
def national(extra,ols=False):
    x=features.dropna(subset=base+extra+['target'])
    rows=[]
    for (t,k),q in x.groupby(['year','fold']):
        tr=x[(x.year+1<=t)&(x.fold!=k)]
        n=tr.code.nunique()
        if n<30: continue
        assert not set(q.code)&set(tr.code)
        row=q[['code','year','fold']].copy()
        row['train_systems']=n
        row['actual']=np.exp(q.level+q.target).round(6)
        row['persist']=np.exp(q.level).round(6)
        row['trend']=np.exp(q.level+q.recent)
        for v in ['base']+extra:
            cols=base+([] if v=='base' else [v])
            row[v]=predict(tr,q,cols,False)
            if ols: row[v+'_ols']=predict(tr,q,cols,True)
        rows.append(row)
    return pd.concat(rows).sort_values(['code','year']).reset_index(drop=True)

# Same forecast date and same training cases for every pair within each comparison.
N=national(['intake','ratio'],True)
assert np.allclose(N.intake_ols,N.ratio_ols,rtol=1e-10)
D=national(['intake','lag1','lag2'])
A=national(['intake','latest','annual'])
F=national([])
F=F.merge(N[['code','year','intake','base']],on=['code','year'],how='left',validate='1:1',suffixes=('','_paired'))
F['used_intake']=F.intake.notna()
F['policy']=F.intake.fillna(F.base)
F['control']=F.base_paired.fillna(F.base)
audit=features[['code','year','fold']].copy()
for k in ['level','recent','long','school','age','target','intake','lag1','lag2','annual']:
    audit[k]=features[k].notna()
for name,frame in [('eligible',F),('paired',N),('delayed',D),('annual_sample',A)]:
    audit[name]=features.index.isin(features.merge(frame[['code','year']],on=['code','year'],how='left',indicator=True).query('_merge=="both"').index)
save(audit,'coverage')

# Local pooled transition factors use only the three preceding year-to-year transitions.
can=load('source_cells.csv','95246619b8dd9abc0815930367584fdb543014f58fde6eaaa8926ee1d9bb749f')
can=can.pivot(index=['GEO','year'],columns='grade',values='VALUE')
tx=load('texas.csv','421c96b7facf6288698a8e9d8244ff392ae170ca9039856759441cc3dbbd1043')
tx['release']=pd.to_datetime(tx.month,format='%B %Y')
tex=tx.assign(code='Texas').set_index(['code','year'])[['g6','g7','g8','g9']]
tex.columns=range(6,10)
def grades(data,release=None):
    rows=[]
    for (c,t),g in data.iterrows():
        def count(j,d=0):
            return data[j].get((c,t-d),np.nan)
        def total(d):
            return sum(count(j,d) for j in (7,8,9))
        def advance(j,d=0):
            return count(j,d)*sum(count(j+1,d+i) for i in range(3))/sum(count(j,d+i) for i in range(1,4))
        retained=advance(7)+advance(8)
        row=dict(code=c,year=t,persist=total(0),actual=total(-1),trend=total(0)**2/total(1),
            rawbase=2*g[7]+g[8],raw=g[6]+g[7]+g[8],base=g[7]+retained,intake=advance(6)+retained,
            lag1=advance(6,1)+retained,lag2=advance(6,2)+retained,
            entering=g[6],leaving=g[9],incoming=advance(6),continuing=retained)
        if release is not None:
            deadline=pd.Timestamp(t+1,8,31)
            row['cutoff']=deadline
            row['in_time']=release.loc[t]<=deadline
            row['target_later']=release.get(t+1,pd.NaT)>deadline
            if row['in_time']:
                assert (release.loc[:t]<=deadline).all()
        rows.append(row)
    all_rows=pd.DataFrame(rows)
    pool=all_rows if release is None else all_rows[all_rows.in_time&all_rows.target_later]
    primary=pool.dropna(subset=['base','actual','intake','persist','trend','rawbase','raw'])
    delayed=primary.dropna(subset=['lag1','lag2'])
    return primary,delayed,all_rows
C,CD,coverage=grades(can)
save(coverage[['code','year']].assign(paired=coverage.index.isin(C.index),delayed=coverage.index.isin(CD.index)),'canada_coverage')
T,TD,ta=grades(tex,tx.set_index('year').release.sort_index())
save(ta[['code','year','cutoff','in_time','target_later']].assign(paired=ta.index.isin(T.index),delayed=ta.index.isin(TD.index)),'texas_coverage')
# Inference concerns test losses conditional on the fitted predictions. Bootstrap
# draws are paired across models and dates. A single state has no such interval.
summary=[]; comparison=[]; omissions=[]; systems=[]; annual=[]
def losses(frame,model):
    d=frame.actual-frame[model]
    return pd.DataFrame(dict(code=frame.code,year=frame.year,mse=np.log(frame.actual/frame[model])**2,
        mae=d.abs(),ape=100*d.abs()/frame.actual,under=100*(d>0).astype(float),
        short=d.clip(lower=0),weighted=d.abs()+d.clip(lower=0)))
def score(name,x,models,pairs,primary=False):
    if not len(x): return
    save(x,name)
    ll={}
    for model in models:
        assert (x[model]>0).all() and (x.actual>0).all()
        loss=losses(x,model)
        by=loss.drop(columns='year').groupby('code').mean()
        ll[model]=by
        systems.append(by.assign(sample=name,model=model).reset_index())
        m=by.mean().to_dict()
        summary.append(dict(sample=name,model=model,n=len(x),first=x.year.min(),last=x.year.max(),systems=len(by),
                         misses=int((loss.under>0).sum()),conditional=100*m['short']/m['under'] if m['under'] else None,**m))
    for old,new in pairs:
        a,b=ll[old],ll[new]
        delta=b-a
        main=primary and (old,new)==('base','intake')
        alpha=.025 if main else .05
        record=dict(sample=name,base=old,added=new,n=len(x),systems=len(a),improved=int((delta.mse<0).sum()),
                    mae_improved=int((delta.mae<0).sum()),median_ape=delta.ape.median(),mse_coverage=1-alpha if len(a)>1 else None,other_coverage=.95 if len(a)>1 else None)
        if len(a)>1:
            draw=np.random.default_rng(291203).integers(0,len(a),size=(20000,len(a)))
        for metric in a:
            def change_loss(u,v):
                return 100*(v/u-1) if metric=='mse' else v-u
            record[metric]=change_loss(a[metric].mean(),b[metric].mean())
            if len(a)>1:
                z=change_loss(a[metric].to_numpy()[draw].mean(axis=1),b[metric].to_numpy()[draw].mean(axis=1))
                tail=alpha/2 if metric=='mse' else .025
                record[metric+'_lo'],record[metric+'_hi']=np.quantile(z,[tail,1-tail])
        comparison.append(record)
        if main or name=='texas' and (old,new)==('base','intake'):
            la,lb=losses(x,old),losses(x,new)
            def contrast(mask):
                aa=la[mask].groupby('code').mean().drop(columns='year')
                bb=lb[mask].groupby('code').mean().drop(columns='year')
                changes=(bb-aa).mean().to_dict()
                changes['mse']=100*(bb.mse.mean()/aa.mse.mean()-1)
                return dict(n=int(mask.sum()),systems=len(aa),wins=int((bb.mse<aa.mse).sum()),**changes)
            for label,index in [('system',x.code),('year',x.year),('block',5*(x.year//5))]:
                for k in sorted(index.unique()):
                    if (index!=k).any():
                        omissions.append(dict(sample=name,omit=label,key=k,**contrast(index!=k)))
                    if label=='year':
                        annual.append(dict(sample=name,origin=k,**contrast(index==k)))
            for condition,mask in [('target2020_21',(x.year+1).isin([2020,2021])),('other',~(x.year+1).isin([2020,2021]))]:
                if mask.any():
                    annual.append(dict(sample=name,origin=condition,**contrast(mask)))
common=['base','intake','persist','trend']
pairs=[(m,'intake') for m in ('base','persist','trend')]
score('national',N,common+['ratio','base_ols','intake_ols','ratio_ols'],pairs+[
    ('base','ratio'),('base_ols','intake_ols'),('base_ols','ratio_ols')],True)
score('features',A,common+['latest','annual'],pairs+[('base','latest'),('base','annual')])
score('fallback',F,['base','policy','control','persist','trend'],[('control','policy'),('base','policy')])
for name,x in [('canada',C),('texas',T)]:
    score(name,x,common+['raw','rawbase'],pairs+[('rawbase','raw'),('raw','intake')],name=='canada')
for name,x in [('national_delay',D),('canada_delay',CD),('texas_delay',TD)]:
    score(name,x,common+['lag1','lag2'],pairs+[('base','lag1'),('base','lag2'),('intake','lag1'),('intake','lag2')])
# Post-protocol geographic diagnostic. Keep full frozen scores intact above.
# Northwest Territories changed boundary in 1999; the three transitions use
# pre-1999 cohorts up to and including origin 2001, or 2003 with 2 years' delay.
score('canada_boundary',C[(C.code!='Northwest Territories')|(C.year>=2002)],common,pairs)
score('canada_boundary_delay',CD[(CD.code!='Northwest Territories')|(CD.year>=2004)],common+['lag1','lag2'],
      [('base',v) for v in ['intake','lag1','lag2']])
for name,items in [('losses',summary),('paired',comparison),('omissions',omissions),('calendar',annual)]:
    save(pd.DataFrame(items),name)
save(pd.concat(systems),'systems')
print(pd.DataFrame(comparison).query('base=="base"')[['sample','added','n','systems','improved','mse','mse_lo','mse_hi','mae','weighted']].round(3).to_string(index=False))
from figures_new import charts
charts()
