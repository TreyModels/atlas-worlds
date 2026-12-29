"""Exploratory diagnostics after the historical comparison. Do not select a new winner."""
from models import *
from compare import compile_data,moments,evaluate
import warnings
warnings.filterwarnings('ignore',category=FutureWarning)

def balanced():
    # End every training window before the first evaluation origin.
    # Replace imposed signs and the joint multi-outcome filter by re-estimation on enrolment alone.
    a=peers(panel(),[0,1,2])
    a=a[(a.fold.lt(3)&a.year.between(2001,2010))|(a.fold.ge(3)&a.year.between(2014,2021))]
    a=a.dropna(subset=['E','dE','inc','dinc','ageLog','dageLog'])
    records=[];details=[]
    for i,s in enumerate(S):
        b=a[a.stage.eq(s)].copy()
        tr=b.fold.lt(3).to_numpy()
        x,F,_=prepare(b,s,tr,13660+i)
        y=x.outE.to_numpy()
        train=tr&np.isfinite(y)
        valid=(~tr)&np.isfinite(y)
        assert x.year[train].max()+3<x.year[valid].min()
        z=x[BASE+['urbanNA','fertilityNA','wage_empNA']].to_numpy()
        w=weights(x[train])
        pred=x.loc[valid,['stage','code','year','E','outE']].copy()
        pred['period']=pd.cut(pred.year,[2013,2016,2019,2021],labels=['2014-16','2017-19','2020-21']).astype(str)
        pred['both']=pred.groupby('code').period.transform('nunique').eq(3)
        choices=['development','motor','diffusion','motor_diffusion']
        pred['zero']=0.
        for name in choices:
            cols=[K.index(f) for f in MODELS[name]]
            terms=np.c_[z,F['E'][:,cols]]
            pred[name]=ridge(scale(terms,train,w),y,train,w)[valid]
        details.append(pred)
        for part,t in [('all',pred),('same_systems',pred[pred.both])]:
            for period,g in t.groupby('period'):
                for name in choices+['zero']:
                    v=g.assign(loss=(g.outE-g[name]).abs()).groupby('code')[['loss','outE',name,'E']].mean()
                    records.append(dict(stage=s,sample=part,origin=period,model=name,systems=len(v),windows=len(g),
                                    start=v.E.mean(),actual=v.outE.mean(),predicted=v[name].mean(),mae=v.loss.mean()))
    save(pd.concat(details),'timing_cases')
    save(pd.DataFrame(records),'timing')

def misses():
    a,f,q,_=compile_data()
    m=moments(a,f,q,True);v=moments(a,f,q,False)
    k=pd.read_csv(R/'noise.csv').multiplier.iloc[-1]
    result=q[q.used].copy()
    result['observed']=v['raw'];result['margin']=v['scale']*k*np.maximum(.25,2*v['se'])
    for name in MAIN:
        t=THETA[name]
        take=(np.abs(t@m['x'].T-m['y'])<=k*np.maximum(.25,2*m['se'])).all(1)
        assert take.any()
        result[name]=v['base']+v['scale']*(v['x']@t[take].mean(0))
    diff=result[MAIN].sub(result.observed,axis=0)
    result['too_high']=diff.gt(result.margin,axis=0).sum(1)
    result['too_low']=diff.lt(-result.margin,axis=0).sum(1)
    save(result,'joint_patterns')
    print(result[result.too_high.eq(5)|result.too_low.eq(5)].round(2).to_string(index=False))

def coverage():
    p=pd.read_csv(R/'predictions.csv').query("outcome=='E'")
    x=panel()
    x['clean']=~x[['roll_flag','age_flag']].fillna('').apply(lambda q:q.str.contains('EST')).any(axis=1)
    g=x.groupby(['code','stage']).clean
    x['unmarked']=x.clean & g.shift(3,fill_value=False) & g.shift(-3,fill_value=False)
    x['three_inputs']=x[['W','G','H']].notna().all(axis=1)
    keys=['stage','code','year']
    p=p.merge(x[keys+['unmarked','three_inputs']],on=keys,validate='1:1')
    p['same_rows']=p.groupby(['code','year']).stage.transform('nunique').eq(3)
    p['zero']=0.
    choices=MAIN+['zero']
    details=[]
    for key in ['unmarked','three_inputs','same_rows','complete']:
        for level,g in p[p[key]].groupby('stage'):
            err=g[choices].sub(g.actual,axis=0).abs().groupby(g.code).mean()
            row=dict(stage=level,subset=key,systems=len(err),windows=len(g))
            if len(err)>=8:row.update(err.mean().to_dict())
            details.append(row)
    save(pd.DataFrame(details),'coverage_checks')
    # Prior diagnostics flag impossible rankings and very large changes in the higher series.
    d=pd.read_csv(D/'data/completion.csv.gz').query("sample=='MICS'")
    v=d[['bottom0','top0','bottom1','top1']]
    d['boundary']=((v==0)|(v==1)).any(axis=1)
    d['large']=((d.top1-d.top0).abs()>=.40)|((d.bottom1-d.bottom0).abs()>=.40)
    d['inverted']=(d.top0<d.bottom0)|(d.top1<d.bottom1)
    d['screen']=~(d.boundary|d.large|d.inverted)
    q=pd.read_csv(R/'survey_cases.csv').query("sample=='MICS' and rule=='common'")
    q=q.merge(d,on=['stage','sample','code','start','end'],validate='1:1')
    save(q,'survey_screen')
    print(q[q.screen].groupby('stage').agg({'same_direction':['size','sum'],'error':lambda z:z.abs().mean()}))

if __name__=='__main__':
    balanced()
    misses()
    coverage()
