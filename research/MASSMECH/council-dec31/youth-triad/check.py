"""Reconstruct the paired growth comparison and check sensitivity to window spacing."""
from triad import *
from growth import groups
from scipy.stats import t
x=history()
sample=pd.read_csv(root/'windows.csv.gz')
assert sample.code.nunique()==73
assert sample.groupby('code').fall.nunique().min()==2
assert sample.during_GDP.gt(0).all()
assert sample.during_adult_jobs.lt(0).eq(sample.fall).all()
results=pd.read_csv(root/'growth.csv').query("scope=='all'").set_index('measure')
for name in results.index:
    for flag,side in [(True,'fall'),(False,'rise')]:
        value=sample[sample.fall.eq(flag)].groupby('code')[name].mean().mean()
        assert np.isclose(value,results.loc[name,side])
rows=[]
for key in ['during_upper','during_college','later_upper','later_college']:
    g=sample[key].gt(0).groupby([sample.code,sample.fall]).mean().unstack()
    rows.append(dict(measure=key,fall=100*g[True].mean(),rise=100*g[False].mean(),
                     majority_both=(g.min(axis=1)>.5).sum(),countries=len(g)))
pd.DataFrame(rows).to_csv(root/'persistence.csv',index=False,float_format='%.8g')
print(pd.DataFrame(rows))
annual=[]
for offset in range(6):
    z=x[x.year.mod(6).eq(offset)]
    for row in groups(z,'spaced_'+str(offset)):
        if row['measure']=='during_youth':
            annual.append(row)
pd.DataFrame(annual).to_csv(root/'spacing.csv',index=False,float_format='%.8g')
print(pd.DataFrame(annual)[['scope','countries','difference','adj_estimate','adj_low','adj_high']].round(2))
# Reconstruct the adjusted coefficient with weighted least squares and explicit country and year effects.
import statsmodels.api as sm
v=sample[['code','year','fall']].merge(x,on=keys,validate='one_to_one')
terms=['fall','during_GDP']+['b_'+k for k in core+sizes]+['during_'+k for k in sizes]
design=pd.concat([v[terms].astype(float),pd.get_dummies(v.code,dtype=float),
                  pd.get_dummies(v.year,drop_first=True,dtype=float)],axis=1)
model=sm.WLS(v.during_youth,design,weights=1/v.groupby('code').code.transform('size')).fit(
    cov_type='cluster',cov_kwds={'groups':v.code},use_t=True)
print('WLS',model.params['fall'],model.conf_int().loc['fall'].to_list())
assert np.isclose(model.params['fall'],results.loc['during_youth','adj_estimate'],atol=1e-6)
