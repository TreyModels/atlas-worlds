"""Additional diagnostic tests. Pooled comparisons are descriptive and remain on previously examined data."""
from pathlib import Path
import numpy as np,pandas as pd
import statsmodels.api as sm
from scipy.stats import t
from statsmodels.stats.multitest import multipletests
root=Path(__file__).resolve().parent
o=root if (root/'results.csv').exists() else root/'fifteen'
d=pd.read_csv(o/'national.csv.gz').set_index(['code','year']).sort_index()
def at(v,j):
    ix=v.index
    return v.reindex(pd.MultiIndex.from_arrays([ix.get_level_values(0),ix.get_level_values(1)+j])).set_axis(ix)
def ch(v,a,b):return at(v,b)-at(v,a)
r=pd.read_csv(o/'results.csv')
r=r[~r['mode'].str.startswith('sensitivity')].copy()
def add(test,name,mode,z,controls):
    a=z.dropna().copy()
    n=a.index.get_level_values(0).nunique()
    if n<10:return
    a=a.reset_index()
    X=pd.concat([a[['x']+controls],pd.get_dummies(a.year,dtype=float)],axis=1)
    m=sm.OLS(a.y,X).fit(cov_type='cluster',cov_kwds={'groups':a.code},use_t=True)
    lo,hi=m.conf_int().loc['x']
    return dict(test=test,name=name,mode='sensitivity '+mode,n=n,windows=len(a),estimate=m.params.x,se=m.bse.x,lo=lo,hi=hi,p=m.pvalues.x)
rows=[]
# All eligible pause and continued-rise cases. Report baseline differences and pretrends.
for st in ['primary','lower','upper']:
    g=d[st+'_gross']
    prev=ch(g,-6,-3)
    recent=ch(g,-3,0)
    a=pd.DataFrame(dict(x=(recent.abs()<=1).astype(float).where((prev>2)&((recent.abs()<=1)|(recent>2))),income=at(d.gdp_pc,-3),start=at(g,-3),prior=prev))
    for k in ['pupils','teachers']:
        v=d[st+'_'+k]
        z=a.assign(early=ch(v,-9,-6),before=ch(v,-6,-3),after=ch(v,0,3),during=ch(v,-3,0))
        z=z.dropna()
        z=z[z.groupby(level=1).x.transform('nunique')==2]
        for mode,y in [('earlier',z.before-z.early),('after',z.after-z.before),('during',z.during-z.before)]:
            result=add(3,st+' '+k,mode,z.assign(y=y),['income','start','prior'])
            if result:rows.append(result)
# For the electricity comparison, use the reported survey dates for both series.
for st in ['primary','lower','upper']:
    reported=d[st+'_survey'].where(d[st+'_completion'].notna())
    for kind in ['survey','completion']:
        y=d[st+'_'+kind].where(reported.notna())
        e=ch(d.electricity,-3,0)
        v=ch(d.dpt,-3,0)
        z=pd.DataFrame(dict(x=(e+v)/20,other=(e-v)/20,initial=at(y,-3),income=at(d.gdp_pc,-3),growth=ch(d.gdp_pc,-3,0),elec=at(d.electricity,-3),vaccine=at(d.dpt,-3),before=ch(y,-6,-3),after=ch(y,0,3))).dropna()
        z=z[z.groupby(level=0).x.transform('size')>=2]
        z=z.reset_index()
        for mode in ['main','trend']:
            X=pd.concat([z[['x','other','initial','income','growth','elec','vaccine','before']],pd.get_dummies(z.code,dtype=float),pd.get_dummies(z.year,drop_first=True,dtype=float)],axis=1)
            if mode=='trend':
                trends=pd.get_dummies(z.code,dtype=float).mul(z.year-z.groupby('code').year.transform('mean'),axis=0).iloc[:,1:]
                X=pd.concat([X,trends.add_prefix('trend_')],axis=1)
            m=sm.OLS(z.after,X).fit(cov_type='cluster',cov_kwds={'groups':z.code},use_t=True)
            lo,hi=m.conf_int().loc['x']
            rows.append(dict(test=14,name=st+' '+kind+' joint on survey dates',mode='sensitivity '+mode,n=z.code.nunique(),windows=len(z),estimate=m.params.x,se=m.bse.x,lo=lo,hi=hi,p=m.pvalues.x))
# Paired comparison of shared and separated windows. The dependent variable is
# the difference of their changes, so the common control terms stay fixed.
from linearmodels.panel import PanelOLS
R=root.parent if (root.parent/'four-tests').exists() else Path('/Users/treymenefee/code/atlas-wt-massmech-dec30/research/MASSMECH')
u=pd.read_csv(R/'four-tests/03/inputs/source.csv.gz').set_index(['code','year']).sort_index()
log=lambda x:100*np.log(x.where(x>0))
i=log(u.primary_age*u.primary_intake/100)
roll=log(u.lower_roll)
w=pd.read_csv(o/'windows.csv.gz')
for direction,x,y in [('forward',i,roll),('reverse',roll,i)]:
    v=w[(w.test==1)&(w.name==direction+' gap')].set_index(['code','year'])
    fixed=w[(w.test==1)&(w.name==direction+' shared')].set_index(['code','year'])
    assert v.index.equals(fixed.index)
    a=pd.DataFrame(dict(x=ch(x,-3,0)/10,base=at(x,-3),other=at(y,-3),pre=ch(y,-6,-3),pa=ch(log(u.primary_age),-3,0),la=ch(log(u.lower_age),-3,0),y=ch(y,0,3)-ch(y,1,4))).reindex(v.index)
    assert not a.isna().any().any()
    n=a.index.get_level_values(0).nunique()
    m=PanelOLS(a.y,a.drop(columns='y'),entity_effects=True,time_effects=True).fit(cov_type='clustered',cluster_entity=True,group_debias=True,auto_df=False,count_effects=False)
    beta=m.params.x
    se=m.std_errors.x
    width=t.ppf(.975,n-1)*se
    rows.append(dict(test=1,name=direction+' shared minus gap',mode='sensitivity paired',n=n,windows=len(a),estimate=beta,se=se,lo=beta-width,hi=beta+width,p=2*t.sf(abs(beta/se),n-1)))
r=pd.concat([r,pd.DataFrame(rows)],ignore_index=True)
r['holm']=multipletests(r.p,method='holm')[1]
r.to_csv(o/'results.csv',index=False)
print(r.query("holm<.05")[['test','name','mode','n','estimate','holm']].round(4).to_string(index=False))
print(r.query("mode.str.startswith('sensitivity')",engine='python')[['test','name','mode','n','estimate','lo','hi','holm']].round(3).to_string(index=False))
print('tests',len(r))
