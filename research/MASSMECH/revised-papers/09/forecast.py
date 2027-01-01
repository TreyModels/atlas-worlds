"""From this directory run python forecast.py PANEL.csv.gz."""
from regular import *
p=pd.read_csv(sys.argv[1]).sort_values(['code','year']).reset_index(drop=True)
assert p.groupby('code').year.diff().dropna().eq(1).all()
def shift(a,k):return a.groupby(p.code).shift(k)
raw=p.select_dtypes('number').drop(columns='year').astype(float)
x=raw.copy()
for name in x.filter(regex='grade1_(loss|size)').columns:
    x[name]=shift(x[name],1)
x=pd.concat([x,(x-shift(x,3)).add_prefix('delta_'),p[['year']]],axis=1)
y=shift(raw[targets],-3)-raw[targets]
fold=p.code.map({c:i%5 for i,c in enumerate(np.random.default_rng(2026).permutation(sorted(p.code.unique())))})
stages=['lower','upper']
pool={}
for stage,previous in zip(stages,['primary','lower']):
    age=raw[stage+'_age']
    c=raw[previous+'_completion'].where(lambda v:v>0)
    length=raw[stage+'_staff_duration']
    def cohort(k):
        a=shift(age,max(0,-k))
        rate=shift(c,max(0,-k))
        if k>0:
            a+=k*(age-shift(age,3))/3
            rate=(rate+k*(c-shift(c,3))/3).clip(1,100)
        return np.exp(a/100)*rate
    grade=pd.Series(np.nan,index=p.index)
    for n in range(1,8):
        base=sum(cohort(-j) for j in range(n))
        new=sum(cohort(3-j) for j in range(n))
        grade.loc[length==n]=100*np.log(new/base)
    pool[stage]=grade
out=[]
for k in range(5):
    outer=fold.ne(k)&p.year.le(2013)&y.notna().any(axis=1)
    train=outer&fold.ne((k+1)%5)
    val=outer&~train
    test=fold.eq(k)&p.year.between(2017,2021)
    features,_=standardize(x,train)
    for residual in [False,True]:
        labels=y.copy()
        if residual:
            for s in stages:labels[s+'_pupils']-=pool[s]
        labels=labels.loc[:,labels[train].count()>=40]
        center=labels[train].mean()
        scale=labels[train].std(ddof=0).clip(lower=1e-6)
        norm=((labels-center)/scale).clip(-5,5).to_numpy()
        weights,_=smaller(features[train],norm[train],(features[val],norm[val]),81+k)
        pred=predict(features[test],weights)*scale.to_numpy()+center.to_numpy()
        if not residual:
            linear=ridge(features[train],norm[train],features[test])*scale.to_numpy()+center.to_numpy()
            forecasts={}
        for s in stages:
            name=s+'_pupils'
            j=labels.columns.get_loc(name)
            if residual:
                forecasts[s]['hybrid']=pred[:,j]+pool[s][test]
            else:
                q=p.loc[test,['code','year']].copy()
                q['stage']=s
                q['actual']=y[name][test]
                q['base']=raw[name][test]
                q['flat']=0
                q['drift']=(raw[name]-shift(raw[name],3))[test].fillna(0)
                q['ridge']=linear[:,j]
                q['network']=pred[:,j]
                q['progression']=pool[s][test]
                forecasts[s]=q
    out.extend(forecasts.values())
    print('fold',k,flush=True)
cases=pd.concat(out).dropna(subset=['actual'])
cases.to_csv('predictions.csv',index=False)
