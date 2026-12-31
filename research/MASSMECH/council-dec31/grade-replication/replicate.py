from pathlib import Path
import pandas as pd,numpy as np
from scipy.stats import t
from statsmodels.stats.multitest import multipletests
out=Path(__file__).resolve().parent
d=pd.read_csv('matrix-dec31/panel.csv.gz').set_index(['country','year']).sort_index()
assert d.index.is_unique
assert d.groupby(level=0).size().eq(27).all()
s=pd.read_csv('did-economy/structure.csv').query('stage=="primary"').set_index(['code','year']).reindex(d.index)
def shift(v,n):return v.groupby(level=0).shift(-n)
u=pd.read_csv('matrix-dec31/uis.csv').pivot(index=['COUNTRY_ID','YEAR'],columns='INDICATOR_ID',values='VALUE')
r=u['REPR.1.G1.CP']
future=u['21500'].reindex(pd.MultiIndex.from_arrays([r.index.get_level_values(0),r.index.get_level_values(1)+1])).set_axis(r.index)
g=(100*future/r.where(r>=.1)).reindex(d.index)
d=d[['primary_nonrepeat','primary_age']].copy()
d['grade']=100*np.log(g.where(g>0))
d['roll']=d.primary_nonrepeat
d['age']=d.primary_age
def stable(a,b):
    return s.groupby(level=0)[['entry','duration']].transform(lambda z:z.rolling(b-a+1).std().shift(-b)).eq(0).all(axis=1)
def change(v,a,b):return (shift(v,b)-shift(v,a)).where(stable(a,b))
plots=[]
rows=[]
for definition in ['original','symmetric','one rise','population']:
    x=d.age if definition=='population' else d.grade
    before=change(x,-3,0)
    mid=change(x,0,3)
    later=change(x,3,6)
    event=mid>5
    if definition!='one rise':event &= later>0
    previous=event.groupby(level=0).cummax().groupby(level=0).shift(1,fill_value=False)
    control=(mid<=0)&later.notna()
    if definition=='symmetric':control &= later<=0
    selected=(before<=5)&~previous
    z=pd.DataFrame(dict(arm=np.select([event&selected,control&selected],[1,0],np.nan),grade=change(d.grade,0,3),grade_2=change(d.grade,3,6),age=change(d.age,0,3),age_2=change(d.age,3,6),pre=change(d.roll,-3,0),mid=change(d.roll,0,3),post=change(d.roll,3,6)))
    z=z.dropna(subset=['arm','pre','mid','post']).reset_index().rename(columns={'country':'code'})
    if definition=='population':z=z.dropna(subset=['grade','grade_2'])
    z=z[z.groupby('year').arm.transform('nunique')==2].copy()
    a=z[z.arm==1].copy()
    b=z[z.arm==0].copy()
    n=a.code.nunique()
    m=b.code.nunique()
    assert n>0 and m>0
    a['weight']=1/n/a.groupby('code').code.transform('size')
    b['weight']=b.year.map(a.groupby('year').weight.sum())/b.groupby('year').code.transform('size')
    assert np.isclose(b.weight.sum(),1)
    for metric in ['post','did']:
        for v in [a,b]:v['y']=v.post if metric=='post' else v.post-v.pre
        diff=a.y@a.weight-b.y@b.weight
        ref=b.groupby('year').y.mean()
        scores=pd.concat([a.weight*(a.y-a.year.map(ref)-diff),-b.weight*(b.y-b.year.map(ref))])
        scores=scores.groupby(pd.concat([a.code,b.code])).sum()
        se=np.sqrt((scores**2).sum()*len(scores)/(len(scores)-1))
        crit=t.ppf(.975,min(n,m)-1)
        rows.append(dict(definition=definition,metric=metric,treated=n,controls=m,events=len(a),comparisons=len(b),prior_gap=a.pre@a.weight-b.pre@b.weight,mid_gap=a.mid@a.weight-b.mid@b.weight,estimate=diff,lo=diff-se*crit,hi=diff+se*crit,p=2*t.sf(abs(diff/se),min(n,m)-1)))
    plots.append(pd.concat([a,b]).assign(definition=definition))
r=pd.DataFrame(rows)
r['holm']=multipletests(r.p,method='holm')[1]
assert abs(r.estimate.iloc[0]-10.498868)<.00001
r.to_csv(out/'comparisons.csv',index=False)
pd.concat(plots).to_csv(out/'cases.csv',index=False)
print(r.round(3).to_string(index=False))
# At origin t the latest repeater input for the grade reconstruction is dated t+1.
# The starting nonrepeater stock for the forecast is dated t+1, and is not a predictor.
z=pd.DataFrame(dict(grade=change(d.grade,-3,0),age=change(d.age,-3,0),level=shift(d.roll,-1),trend=change(d.roll,-4,-1),population=shift(d.age,-1),demography=change(d.age,-4,-1),y=change(d.roll,1,4)))
z=z[stable(-4,4)].dropna().reset_index().rename(columns={'country':'code'})
z['fold']=z.code.map({k:i%5 for i,k in enumerate(sorted(z.code.unique()))})
base=['level','trend','population','demography']
pred=[]
for (yr,fold),g in z.groupby(['year','fold']):
    a=z[(z.year+4<yr)&(z.fold!=fold)]
    if a.code.nunique()<30:continue
    assert not set(a.code)&set(g.code)
    assert a.year.max()+4<yr
    p=g.copy()
    p['last_training_return']=a.year.max()+4
    p['last_grade_return']=yr+1
    for name,fields in [('base',base),('age_model',base+['age']),('grade_model',base+['grade']),('both',base+['age','grade'])]:
        mu=a[fields].mean()
        sd=a[fields].std(ddof=0).replace(0,1)
        X=((a[fields]-mu)/sd).to_numpy()
        y=a.y-a.y.mean()
        beta=np.linalg.solve(X.T@X+np.eye(len(fields)),X.T@y)
        p[name]=a.y.mean()+((g[fields]-mu)/sd).to_numpy()@beta
    pred.append(p)
f=pd.concat(pred)
assert not f.duplicated(['code','year']).any()
f.to_csv(out/'forecasts.csv',index=False)
results=[]
for new,old in [('age_model','base'),('grade_model','base'),('both','grade_model'),('both','age_model')]:
    loss=pd.DataFrame(dict(code=f.code,new=(f.y-f[new])**2,old=(f.y-f[old])**2)).groupby('code').mean()
    gain=loss.old-loss.new
    n=len(gain)
    b=gain.mean()
    crit=t.ppf(.975,n-1)*gain.sem()
    leave=100*(1-(loss.new.sum()-loss.new)/(loss.old.sum()-loss.old))
    results.append(dict(new=new,old=old,n=n,windows=len(f),improved=(gain>0).sum(),improvement=100*b/loss.old.mean(),difference=b,lo=b-crit,hi=b+crit,p=2*t.sf(abs(b/gain.sem()),n-1),leave_min=leave.min(),leave_max=leave.max()))
r=pd.DataFrame(results)
r['holm']=multipletests(r.p,method='holm')[1]
r.to_csv(out/'scores.csv',index=False)
print(r.round(3).to_string(index=False))
