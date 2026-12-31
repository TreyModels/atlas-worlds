"""Run from the MASSMECH root. The script writes only aggregate results beside itself."""
from pathlib import Path
import numpy as np
import pandas as pd
from scipy.stats import t
from statsmodels.stats.multitest import multipletests

out=Path(__file__).resolve().parent
u=pd.read_csv('matrix-dec31/uis.csv')
u=u[u.MAGNITUDE.isna() & u.QUALIFIER.isna()].pivot(index=['COUNTRY_ID','YEAR'],columns='INDICATOR_ID',values='VALUE').sort_index()
d=pd.read_csv('matrix-dec31/panel.csv.gz').set_index(['country','year']).sort_index()
assert d.index.is_unique
assert d.groupby(level=0).apply(lambda v:np.all(np.diff(v.index.get_level_values(1))==1)).all()

def lag(x,n):return x.groupby(level=0).shift(n)

def forecast(train,test,cols):
    mu=train[cols].mean()
    sd=train[cols].std(ddof=0).replace(0,1)
    x=((train[cols]-mu)/sd).to_numpy()
    y=train.y-train.y.mean()
    beta=np.linalg.solve(x.T@x+np.eye(len(cols)),x.T@y)
    return train.y.mean()+((test[cols]-mu)/sd).to_numpy()@beta

audits=[]
flows=[]
results=[]
files=[]
coverage=[]
for sample in ['main','integer','rounded']:
 for stage,j,grade1,grade2 in [('primary',1,'21500','21502'),('lower_general',2,'41933','41934')]:
    st=stage.split('_')[0]
    z=pd.DataFrame(index=d.index)
    for grade,k in [(1,grade1),(2,grade2)]:
        r=u[f'REPR.{j}.G{grade}.CP'].reindex(z.index)
        n=u[k].reindex(z.index)
        next_n=lag(n,-1)
        v=100*next_n/r.where(r.ge(.1)&r.lt(100)&(next_n>0))
        ok=v.ge(100)&(v>n)&n.gt(0)
        if sample=='integer':ok &= (v-v.round()).abs().le(.1)
        z[f'g{grade}']=v.where(ok)
        z[f'n{grade}']=(z[f'g{grade}']-n).where(n>0)
        z[f'r{grade}']=n
        rcheck=100*next_n/z[f'g{grade}']
        err=(rcheck-r).abs().where(ok)
        rounded=(100*next_n/r.round(2)-v).abs()/v*100
        audits.append(dict(series=sample,stage=stage,grade=grade,possible=v.ge(100).sum(),valid=ok.sum(),max_rate_difference=err.max(),median_from_integer=(v-v.round()).abs().where(ok).median(),max_rounded_pct=rounded[ok].max(),median_rounded_pct=rounded[ok].median()))
    z['roll']=d[st+'_pupils']
    z['age']=d[st+'_age']
    z['gross']=d[st+'_gross']
    total=np.exp(z.roll/100)
    ok=z.notna().all(axis=1)
    audits.append(dict(series=sample,stage=stage,grade='both',possible=ok.sum(),valid=(ok & (z.g1+z.g2<=total+.1)).sum()))
    ok &= z.g1+z.g2<=total+.1
    for k in [-1,1,2]:ok &= lag(z.notna().all(axis=1)&(z.g1+z.g2<=total+.1),k)
    if sample=='rounded':
        for grade,k in [(1,grade1),(2,grade2)]:
            r=u[f'REPR.{j}.G{grade}.CP'].reindex(z.index)
            z[f'g{grade}']=100*lag(z[f'r{grade}'],-1)/r.round(2)
            z[f'n{grade}']=(z[f'g{grade}']-z[f'r{grade}']).where(z[f'r{grade}']>0)
    z['y']=np.log(lag(z.n2,-1)/z.n2)
    z['n2level']=np.log(z.n2)
    z['n2trend']=np.log(z.n2/lag(z.n2,1))
    z['level']=z.roll/100
    z['trend']=(z.roll-lag(z.roll,1))/100
    z['demography']=(z.age-lag(z.age,1))/100
    z['whole']=np.log(z.g1/lag(z.g1,1))
    z['current']=np.log(z.n1/lag(z.n1,1))
    z['earlier']=lag(z.current,1)
    for col in ['n2level','n2trend','level','trend','demography','whole']:
        z[col]=lag(z[col],1)
    z['fixed']=np.log((z.n2/lag(z.n1,1)*z.n1)/z.n2)
    z['dn']=z.n1-lag(z.n1,1)
    z['dr']=z.r1-lag(z.r1,1)
    z['dg']=z.g1-lag(z.g1,1)
    z=z[ok].reset_index().rename(columns={'country':'code'})
    assert np.allclose(z.fixed,z.current)
    assert np.allclose(z.dg,z.dn+z.dr)
    z['kind']=np.select([z.dg<=0,z.dn<=0,z.dr<=0],['no rise','repeaters only','nonrepeaters only'],default='both')
    z['up']=z.y>0
    z['fold']=z.code.map({k:i%5 for i,k in enumerate(sorted(z.code.unique()))})
    base=['n2level','n2trend','level','trend','demography']
    pieces=[]
    for (year,fold),test in z.groupby(['year','fold']):
        train=z[(z.year+2<year)&(z.fold!=fold)]
        if train.code.nunique()<(10 if sample=='integer' else 30):continue
        assert not set(test.code)&set(train.code)
        assert train.year.max()+2<year
        part=test[['code','year','kind','up','y','dn','dr','dg','fixed']].copy()
        part['last_grade_input']=year-1
        part['last_repeater_input']=year
        part['latest_train_return']=train.year.max()+2
        part['target_final_return']=year+2
        part['stage']=stage
        part['series']=sample
        part['flat']=0
        part['base']=forecast(train,test,base)
        for k in ['whole','current','earlier']:
            part[k]=forecast(train,test,base+[k])
        pieces.append(part)
    f=pd.concat(pieces,ignore_index=True)
    assert f.latest_train_return.lt(f.year).all()
    assert f.last_repeater_input.eq(f.year).all()
    assert f.target_final_return.eq(f.year+2).all()
    files.append(f)
    for name,g in [('eligible',z),('scored',f)]:
        coverage.append(dict(series=sample,stage=stage,sample=name,n=len(g),systems=g.code.nunique(),start=g.year.min(),end=g.year.max()))
        for kind,group in g.groupby('kind'):
            flows.append(dict(series=sample,stage=stage,sample=name,kind=kind,windows=len(group),systems=group.code.nunique(),up=group.up.sum(),pct=100*group.up.mean(),equal_country_pct=100*group.groupby('code').up.mean().mean()))
    for new,old in [('whole','base'),('current','base'),('earlier','base'),('current','whole'),('current','earlier'),('fixed','flat'),('fixed','base')]:
        losses=pd.DataFrame({'code':f.code,'new':(f.y-f[new])**2,'old':(f.y-f[old])**2}).groupby('code').mean()
        delta=losses.old-losses.new
        n=len(delta)
        b=delta.mean()
        q=t.ppf(.975,n-1)*delta.sem()
        leave=100*(1-(losses.new.sum()-losses.new)/(losses.old.sum()-losses.old))
        results.append(dict(series=sample,stage=stage,new=new,old=old,systems=n,windows=len(f),improved=(delta>0).sum(),mse_old=losses.old.mean(),mse_new=losses.new.mean(),improvement=100*b/losses.old.mean(),difference=b,lo=b-q,hi=b+q,p=2*t.sf(abs(b/delta.sem()),n-1),leave_min=leave.min(),leave_max=leave.max()))
scores=pd.DataFrame(results)
main=scores.series.eq('main')
scores.loc[main,'holm']=multipletests(scores.loc[main,'p'],method='holm')[1]
scores.loc[~main,['lo','hi','p']]=np.nan
for grp in files:
    assert not grp.duplicated(['code','year']).any()
for a,b in [(files[0],files[4]),(files[1],files[5])]:
    assert a[['code','year']].equals(b[['code','year']])
for name,df in [('scores',scores),('coverage',pd.DataFrame(coverage)),('audit',pd.DataFrame(audits)),('flows',pd.DataFrame(flows)),('forecasts',pd.concat(files))]:
    df.to_csv(out/(name+'.csv'),index=False)
print(pd.DataFrame(coverage).to_string(index=False))
print(scores[main][['stage','new','old','improvement','p','holm']].round(4).to_string(index=False))
