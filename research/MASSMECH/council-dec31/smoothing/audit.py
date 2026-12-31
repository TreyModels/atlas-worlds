import pandas as pd
import numpy as np

a=pd.read_csv('annual.csv')
x=pd.read_csv('windows.csv')
assert not x.duplicated(['code','year']).any()
annual=a.set_index(['code','year'])
def at(k,offset):
    dates=pd.MultiIndex.from_arrays([x.code,x.year+offset])
    return annual[k].reindex(dates).to_numpy()
def ratio(k):
    return at(k,0)/at(k,-1)
def growth(k):
    return 100*np.log(ratio(k)/ratio('deflator_wdi'))-at('population',0)+at('population',-1)
def share(k):
    return 100*(at(k,0)/at('b_total_expend',0)-at(k,-1)/at('b_total_expend',-1))
for k,v in [('b_wages_educ','ew'),('b_wages_health','hw'),('b_total_expend','budget')]:
    assert np.allclose(growth(k),x[v+'_during'],atol=1e-8)
    if v!='budget':assert np.allclose(share(k),x[v+'_share_during'],atol=1e-8)
assert np.allclose(100*np.log(ratio('tax_share'))+at('gdp_pc',0)-at('gdp_pc',-1),x.tax_during,equal_nan=True)
net0=at('b_total_expend',-1)-at('b_wages_educ',-1)
net1=at('b_total_expend',0)-at('b_wages_educ',0)
x['net']=100*np.log(net1/net0/ratio('deflator_wdi'))-at('population',0)+at('population',-1)
x['boost']=x.budget_during
ok=x.five & x.range & x.ew_during.abs().lt(100*np.log(2)) & x.hw_during.abs().lt(100*np.log(2))
summary=[]
estimates=pd.read_csv('review.csv')
for k in ['boost','net']:
    t=x.loc[(x[k].lt(-5)|x[k].abs().le(2))&ok].copy()
    t['fall']=t[k].lt(-5)
    t=t[t.groupby('year').fall.transform('nunique')==2]
    weight=1/t.groupby('code').fall.transform('size')
    assert np.allclose(weight.groupby(t.code).sum(),1)
    # Remove the weighted calendar-year means from the binary exposure and outcome.
    def centered(q):
        y=t.year
        return q-(q*weight).groupby(y).transform('sum')/weight.groupby(y).transform('sum')
    f=centered(t.fall.astype(float))
    for v in ['ew','hw','ew_share','ew_other','ew_hw']:
        estimate=(weight*f*centered(t[v+'_during'])).sum()/(weight*f**2).sum()
        check=estimates.loc[(estimates['sample']==k)&estimates.screen&(estimates.item==v)&(estimates.period=='during'),'est']
        assert np.allclose(estimate,check.iloc[0])
    for b,z in t.groupby('fall'):
        summary.append(dict(sample=k,cut=b,windows=len(z),systems=z.code.nunique(),
            payroll_growth=z.ew_during.gt(0).sum(),health_growth=z.hw_during.gt(0).sum(),
            share_growth=z.ew_share_during.gt(0).sum(),outpaced_other=z.ew_other_during.gt(0).sum(),
            **z.groupby('code')[['ew_during','hw_during','ew_share_during','ew_other_during','budget_during']].mean().mean().to_dict()))
pd.DataFrame(summary).to_csv('review-counts.csv',index=False)
print('Validated',len(x),'annual comparisons and ten estimates using independent formulas.')
