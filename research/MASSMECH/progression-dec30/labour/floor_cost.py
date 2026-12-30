"""Exploratory country panels, fixed WIDE income classification.
Exposure: share of working-age people with more than level k (ISCED11).
Outcomes: employment rates, employee rates, real monthly pay and expected
employee earnings per working-age person. For pay use log points. All
changes use exact same-source dates and unchanged notes within series.
"""
import numpy as np
import pandas as pd
from scipy.stats import t
from pathlib import Path
p=pd.read_csv('labour_panel.csv')
keys=['iso','source','year']
assert not p.duplicated(keys).any()
for k in [1,2,3]:
    for metric in ['emp','paid','real','realhour']:
        p[f'{metric}_gap{k}']=p[f'{metric}_{k+1}']-p[f'{metric}_{k}']
    p[f'expected_{k}']=p[f'real_{k}']+np.log(p[f'paid_{k}'].where(p[f'paid_{k}']>0)/100)
    p[f'expected_gap{k}']=p[f'real_gap{k}']+np.log(p[f'paid_{k+1}']/p[f'paid_{k}'])
    p[f'pair{k}']=100*p[f'pop_{k+1}']/(p[f'pop_{k+1}']+p[f'pop_{k}'])
    p[f'pair{k}']=p[f'pair{k}'].where(p[f'spread{k}'].notna())
    p[f'oldshare{k}']=100*p[f'pop_{k}']/p.known
    p[f'payrel_{k}']=p[f'real_{k}']-np.log(p.pay_TOTAL/p.cpi)
    p[f'emprel_{k}']=p[f'emp_{k}']-p.emp_TOTAL
    p[f'paidrel_{k}']=p[f'paid_{k}']-100*p.employee_TOTAL/p.pop_TOTAL
def pairs(k,h,metric,kind='spread'):
    name=f'{metric}_{k}' if not metric.endswith('gap') else f'{metric}{k}'
    note={'emp':['emp'],'paid':['employee'],'real':['pay'],'realhour':['hourly'],'expected':['pay','employee'],'payrel':['pay'],'emprel':['emp'],'paidrel':['employee']}[metric.replace('_gap','')]
    cols=[f'popnote_{k}',f'popnote_TOTAL']+[f'{v}note_{k}' for v in note]
    if metric.endswith('gap'):cols.extend(f'{v}note_{k+1}' for v in note)
    if metric.endswith('rel'):cols.extend(f'{v}note_TOTAL' for v in note)
    field=f'{kind}{k}'
    sub=p[keys+['income_group',field,name]+cols].dropna()
    z=sub.merge(sub.assign(year=sub.year-h),on=keys,suffixes=('','_end'))
    for col in cols:z=z[z[col]==z[col+'_end']]
    z=z[(z[name].abs()<1e6)&(z[name+'_end'].abs()<1e6)]
    if metric.startswith('paid') and metric=='paid':z=z[z[name].between(0,100)&z[name+'_end'].between(0,100)]
    factor=100 if metric.startswith(('real','expected','payrel')) else 1
    return pd.DataFrame(dict(iso=z.iso,source=z.source,year=z.year,income=z.income_group,level=k,horizon=h,metric=metric,exposure=kind,x0=z[field],x1=z[field+'_end'],y0=z[name]*factor,y1=z[name+'_end']*factor,dx=z[field+'_end']-z[field],dy=(z[name+'_end']-z[name])*factor))
def fit(s,mode):
    if mode=='raw':controls=[]
    elif mode=='calendar':controls=[s.year-2010]
    else:controls=[s.year-2010,s.x0,s.y0]
    X=np.column_stack([np.ones(len(s)),s.dx/10]+controls)
    y=s.dy.values
    n,k=X.shape
    m=s.iso.nunique()
    if m<5 or n<=k or np.linalg.matrix_rank(X)<k:return None
    weights=1/s.groupby('iso').iso.transform('size').values
    inv=np.linalg.pinv(X*np.sqrt(weights[:,None]))*np.sqrt(weights)
    beta=inv@y
    scores=pd.Series(inv[1]*(y-X@beta)).groupby(s.iso.values).sum()
    se=np.sqrt((scores**2).sum()*m/(m-1)*(n-1)/(n-k))
    half=t.ppf(.975,m-1)*se
    return dict(mode=mode,n=n,countries=m,low=s.loc[s.income.str.startswith('Low '),'iso'].nunique(),slope=beta[1],lo=beta[1]-half,hi=beta[1]+half,p=2*t.sf(abs(beta[1]/se),m-1))
def run():
    frames=[]
    estimates=[]
    for h in [3,5]:
        for k in [1,2,3]:
            for metric in ['emp','paid','real','realhour','expected','emp_gap','paid_gap','real_gap','expected_gap','emprel','paidrel','payrel']:
                if k==3 and metric.endswith('gap'):continue
                for kind in ['spread','pair']:
                    s=pairs(k,h,metric,kind)
                    frames.append(s)
                    for mode in ['raw','calendar','adjusted']:
                        r=fit(s,mode)
                        if r:estimates.append(dict(level=k,horizon=h,metric=metric,exposure=kind,**r))
    f=pd.DataFrame(estimates)
    pd.concat(frames).to_csv('floor_labour_windows.csv',index=False)
    f.to_csv('floor_labour_results.csv',index=False)
    print(f.query("horizon==3 and exposure=='spread' and mode=='adjusted'").round(2).to_string(index=False))
    print(f.query("horizon==3 and exposure=='spread' and mode=='calendar' and metric in ['emp','paid','real','expected']").round(2).to_string(index=False))
if __name__=='__main__':run()
