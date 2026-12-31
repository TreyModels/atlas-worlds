"""Check whether the upper-secondary association requires actual expansion in pupil numbers."""
from pathlib import Path
import pandas as pd
import numpy as np
from scipy import linalg,stats
here=Path(__file__).resolve().parent
src=here.parent/'youth-global'
p=pd.read_csv(src/'panel.csv.gz').set_index(['code','year']).sort_index()
for i in (3,-1,-3,-4):
    df=p[['upper_age','upper_gross','upper_logroll','youth_u','adult_u','gdp_log','youth_log','upper_completion','upper_net','reported_u']].copy().reset_index()
    df.year+=i
    p=p.join(df.set_index(['code','year']).add_suffix(str(i)))
p=p.reset_index()
p['growth']=(p.upper_gross-p.upper_gross3)/5
p['delta']=p['youth_u-3']-p.youth_u
p['fiscal']=p.gdp_log-p.gdp_log3
p['age_delta']=100*np.log(p.upper_age/p.upper_age3)
p['roll_delta']=p.upper_logroll-p.upper_logroll3
p['youth_delta']=p.youth_log-p.youth_log3
p['next_youth_delta']=p['youth_log-3']-p.youth_log
p['youth_delta_disjoint']=p['youth_u-4']-p['youth_u-1']
p['future_age']=100*np.log(p['upper_age-3']/p.upper_age)
p['continuing']=p['upper_gross-3']-p.upper_gross
p['previous_ue']=p.youth_u-p.youth_u3
p['roll_effect']=(np.exp(p.upper_logroll/100)-np.exp(p.upper_logroll3/100))*(1/p.upper_age+1/p.upper_age3)*10
p['cohort_effect']=(1/p.upper_age-1/p.upper_age3)*(np.exp(p.upper_logroll/100)+np.exp(p.upper_logroll3/100))*10
p['residual']=p.growth-p.roll_effect-p.cohort_effect
x=p.dropna(subset=['growth','delta','continuing','age_delta','gdp_log3','fiscal','youth_u3','region']).copy()
x=x[x.groupby('code').year.transform('size')>=2]
print('gross ratio identity error, quantiles',x.residual.abs().quantile([.5,.95,.99,1]).to_dict())
print('counts',x.groupby([x.roll_delta>0,x.age_delta>=0]).growth.agg(['size','mean','std']).to_string())
print('n years by growth',x.groupby(pd.cut(x.growth,[-100,-1,0,1,2,100]),observed=True).delta.agg(['size','mean','std']).to_string())
x['growing']=x.roll_delta.gt(0).astype(float)
x['cohort_growth']=x.age_delta.ge(0).astype(float)
x['rise']=x.growth.gt(0).astype(float)
x['rise_component']=x.growth*x.rise
x['rise_roll']=x.growth*x.growing
x['rise_cohort']=x.growth*x.cohort_growth
x['income']=x.income_group.str.contains('Low|middle',case=False).astype(float)
x['high']=1-x.income
x['rise_high']=x.growth*x.high
x['above100']=x.upper_gross3.ge(100).astype(float)
x['rise_over']=x.growth*x.above100
x['growth_lower']=(x.growth.clip(lower=0))
x['age_down']=x.age_delta.clip(upper=0)
x['age_up']=x.age_delta.clip(lower=0)
x['ratio_growth']=x.growth*5
x['regional']=x.region+'-'+x.year.astype(str)
out=[]
std=['upper_gross3','youth_u3','gdp_log3','fiscal','age_delta']
def fit(name,data,variables=['growth'],controls=std,outcome='delta',fe='year'):
    z=data.dropna(subset=[outcome,*variables,*controls]).copy()
    z=z[z.groupby('code').year.transform('size')>=2]
    g=z.code.nunique()
    n=len(z)
    w=1/z.groupby('code').year.transform('size').to_numpy()
    X=np.column_stack([z[variables+controls].to_numpy(),pd.get_dummies(z.code,dtype=float),pd.get_dummies(z[fe],drop_first=True,dtype=float)])*np.sqrt(w[:,None])
    y=z[outcome].to_numpy()*np.sqrt(w)
    co,_,rank,_=linalg.lstsq(X,y,lapack_driver='gelsy')
    err=y-X@co
    assert rank==X.shape[1]
    inv=linalg.solve(X.T@X,np.eye(rank)[:,:len(variables)],assume_a='pos')
    score=pd.DataFrame((X@inv)*err[:,None]).groupby(z.code.to_numpy()).sum()
    varmat=score.T@score*g/(g-1)*(n-1)/(n-rank)
    for j,var in enumerate(variables):
        se=np.sqrt(varmat.iloc[j,j])
        crit=stats.t.ppf(.975,g-1)
        out.append(dict(test=name,variable=var,countries=g,n=n,coef=co[j],se=se,low=co[j]-crit*se,high=co[j]+crit*se,p=2*stats.t.sf(abs(co[j]/se),g-1)))
        print(name,var,g,n,round(co[j],3),round(se,3))
