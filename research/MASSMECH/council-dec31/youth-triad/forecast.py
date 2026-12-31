"""Hold out countries and test whether changes improve prediction over past levels."""
from triad import *
from scipy.stats import t
def forecast(x,scope):
    prior=['b_'+v for v in core+sizes]+['during_'+v for v in sizes]
    econ=['during_GDP','during_adult_jobs']
    school=['during_upper','during_college']
    labor=['during_youth','during_adult']
    target=['later_youth','later_upper','later_college','later_GDP','later_adult_jobs']
    x=x.dropna(subset=prior+econ+school+labor+target+['fold','region']).copy()
    x['fold']=x.fold.astype(int)
    x=x[x.groupby('code').code.transform('size')>=2]
    x['weight']=1/x.groupby('code').code.transform('size')
    outputs=[]
    for fold in x.fold.unique():
        train=x[x.fold.ne(fold)]
        test=x[x.fold.eq(fold)]
        assert not set(train.code)&set(test.code)
        for key,cols in [('levels',[]),('economy',econ),('school',school),('labour',labor),
                         ('own_history',None),('labour_economy',labor+econ),('labour_school',labor+school),
                         ('all',labor+econ+school)]:
            for y in target:
                terms=prior+(['during_'+y[6:]] if cols is None else cols)
                design=pd.concat([x[terms],pd.get_dummies(x.region,dtype=float),
                                  pd.Series(1.,index=x.index,name='constant')],axis=1)
                w=np.sqrt(train.weight.to_numpy())
                coeff=np.linalg.lstsq(design.loc[train.index].to_numpy()*w[:,None],train[y].to_numpy()*w,rcond=None)[0]
                prediction=design.loc[test.index].to_numpy()@coeff
                outputs.append(pd.DataFrame(dict(scope=scope,code=test.code,year=test.year,model=key,
                                                 outcome=y,actual=test[y],predicted=prediction)))
    return pd.concat(outputs)

def evaluation(p):
    p['error']=p.predicted-p.actual
    p['absolute']=p.error.abs()
    p['squared']=p.error**2
    records=[]
    for (scope,y),v in p.groupby(['scope','outcome']):
        g=v.groupby(['code','model'])[['absolute','squared']].mean().unstack()
        for model in g.absolute:
            change=g.absolute[model]-g.absolute.own_history
            se=change.std()/np.sqrt(len(g))
            radius=t.ppf(.975,len(g)-1)*se
            records.append(dict(scope=scope,outcome=y,model=model,countries=len(g),
                                MAE=g.absolute[model].mean(),RMSE=np.sqrt(g.squared[model].mean()),
                                change=change.mean(),low=change.mean()-radius,high=change.mean()+radius))
    return pd.DataFrame(records)

def china():
    # A descriptive comparison of four-year changes, excluding China from the fitted slope.
    rows=[]
    for src in ['wdi','direct']:
        x=history(h=4,direct=src=='direct')
        controls=['b_'+f for f in core+sizes]+['during_'+f for f in sizes]
        indicators=['during_GDP','during_adult_jobs','during_upper','during_college']
        test=x[x.year.eq(2019)&x.code.eq('CHN')].iloc[0]
        for spec,terms in [('economy',indicators[:2]),('combined',indicators)]:
            z=x[x.code.ne('CHN')].dropna(subset=terms+controls+['during_youth','region'])
            z=z[z.groupby('code').code.transform('size')>=2]
            a,w,keys=within(z,z[terms+controls+['during_youth']].to_numpy(float),'main')
            coefs=np.linalg.lstsq(a[:,:-1]*np.sqrt(w[:,None]),a[:,-1]*np.sqrt(w),rcond=None)[0]
            contributions=test[terms].to_numpy(dtype=float)*coefs[:len(terms)]
            rows.append(dict(source=src,spec=spec,countries=z.code.nunique(),windows=len(z),
                             actual=test.during_youth,GDP=test.during_GDP,adult_jobs=test.during_adult_jobs,
                             upper=test.during_upper,college=test.during_college,
                             **dict(zip(terms,contributions)),subtotal=sum(contributions)))
    d=pd.DataFrame(rows)
    d.to_csv(root/'china.csv',index=False,float_format='%.8g')
    print(d.round(2).to_string(index=False))

if __name__=='__main__':
    x=history()
    p=pd.concat([forecast(x,'all'),forecast(x[x.income.ne('High income countries')],'LMIC'),
                 forecast(history(observed=True),'survey'),forecast(history(gap=1),'gap')])
    d=evaluation(p)
    d.to_csv(root/'forecast.csv',index=False,float_format='%.8g')
    print(d.query("scope=='all' and outcome=='later_youth'").round(3).to_string(index=False))
    china()
