import numpy as np
import pandas as pd
from pathlib import Path
from scipy.stats import t
root=Path(__file__).resolve().parent
df=pd.read_csv(root/'pairs.csv')
results=[]
def fit(a,group='Total',signal='youth_u',model='full',scope='all',skip=False,min_countries=10):
    z=a.copy()
    for i in ('0','1'):
        z['c'+i]=z[group+i] if '-' not in group else z[group.split('-')[0]+i]-z[group.split('-')[1]+i]
    z['gain']=z.c1-z.c0
    z['x']=(z[signal+'1']-z[signal+'0'])/5
    z['gdp_delta']=z.gdp_log1-z.gdp_log0
    z['adult_delta']=z.adult_u1-z.adult_u0
    z['mics']=z.program.eq('MICS').astype(int)
    factors=['c0','gap',signal+'0','gdp_log0','gdp_delta']
    if model=='adult':factors+=['adult_u0','adult_delta']
    if model=='simple':factors=['c0','gap',signal+'0']
    if model=='no_base':factors.remove('c0')
    if model=='compact':factors+=['year','mics']
    if model=='raw':factors=[]
    z=z.dropna(subset=['x','gain','region']+factors)
    if z.code.nunique()<min_countries:return
    w=1/z.groupby('code').code.transform('size').to_numpy()
    X=np.column_stack([np.ones(len(z)),z[['x']+factors]])
    if model not in ('raw','compact'):
        X=np.column_stack([X,pd.get_dummies(z.year,drop_first=True,dtype=float)])
    X=X*np.sqrt(w[:,None])
    y=z.gain.to_numpy()*np.sqrt(w)
    dfree=len(y)-np.linalg.matrix_rank(X)
    if dfree<5:return
    inv=np.linalg.pinv(X)
    b=inv@y
    scores=np.bincount(pd.factorize(z.code)[0],weights=inv[1]*(y-X@b))
    n=len(scores)
    se=np.sqrt(scores@scores*n/(n-1)*(len(y)-1)/dfree)
    crit=t.ppf(.975,n-1)
    row=dict(stage=z.stage.iloc[0],group=group,signal=signal,model=model,scope=scope,
             systems=n,windows=len(z),df=dfree,estimate=b[1],low=b[1]-crit*se,high=b[1]+crit*se,
             p=2*t.sf(abs(b[1]/se),n-1),avg=np.average(z.gain,weights=w))
    if not skip: results.append(row)
    return row
def adjust(idx):
    p=out.loc[idx,'p'].sort_values()
    out.loc[p.index,'holm']=np.minimum(1,np.maximum.accumulate(p.to_numpy()*np.arange(len(p),0,-1)))
influence=[]
for stage,d in df.groupby('stage'):
    d=d.dropna(subset=['youth_u0','youth_u1','gdp_log0','gdp_log1'])
    for model in ['full','raw','compact','simple','adult','no_base']:fit(d,model=model)
    for scope in ['DHS','MICS','pre','separate','agree','shared','same_source']:
        a=d[d.program.eq(scope)] if scope in ['DHS','MICS'] else d[d[scope]]
        for model in ['full','compact','raw']:fit(a,scope=scope,model=model)
    for inc,a in d.groupby('income'):
        for model in ['compact','raw','full']:fit(a,scope=inc,model=model)
    for signal in ['youth_excess','youth_emp','reported_u','youth_unemp_pop','youth_usame','youth_uprior','youth_ulater','young']:
        a=d[d.same_source] if signal=='young' else d
        for model in ['full','compact']:fit(a,signal=signal,model=model)
    for m in ['full','compact']:fit(df[df.stage.eq(stage)],signal='youth_ufixed3',model=m,scope='fixed3')
    for code in sorted(d.code.unique()):
        row=fit(d[d.code.ne(code)],skip=True)
        if row:influence.append(dict(code=code,**row))
    for name,groups in [('sex',['Female','Male']),('location',['Rural','Urban']),('wealth',['Q1','Q2','Q3','Q4','Q5'])]:
        z=d.dropna(subset=[g+k for g in groups for k in ('0','1')])
        for g in groups+['-'.join([groups[0],groups[-1]])]:
            for model in ['full','compact','raw']:fit(z,g,model=model,scope=name)
    for group,signal in [('Male','men_u'),('Female','women_u')]:fit(d,group,signal,scope='matched_sex')
    common=df.dropna(subset=['youth_u0','youth_u1','gdp_log0','gdp_log1'])
    keys=['code','program','year','year1']
    common=common[common.stage.ne(stage)][keys]
    fit(d.merge(common,on=keys),scope='common')
out=pd.DataFrame(results)
out['holm']=np.nan
adjust(out.query("group=='Total' and scope=='all' and model=='full' and signal=='youth_u'").index)
adjust(out.query("group.str.contains('-') and model=='full' and stage=='upper'").index)
out.to_csv(root/'results.csv',index=False,float_format='%.8g')
pd.DataFrame(influence).to_csv(root/'influence.csv',index=False,float_format='%.8g')
if __name__=='__main__':print(out.query("model=='full' and (signal=='youth_u' or stage=='upper')")[['stage','group','signal','scope','systems','windows','df','estimate','low','high','p','holm']].round(3).to_string(index=False))
