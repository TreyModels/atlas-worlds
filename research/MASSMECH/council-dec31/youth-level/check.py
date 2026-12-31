"""Matched age, source and calendar evidence with influence and break checks."""
from pathlib import Path
import pandas as pd
import numpy as np
from scipy.stats import t
import statsmodels.api as sm
from statsmodels.stats.multitest import multipletests
out=Path(__file__).resolve().parent
p=pd.read_csv(out/'panel.csv.gz',low_memory=False)
x=pd.read_csv(out/'changes.csv.gz',low_memory=False)
files=Path.home()/'overnight-research-local/massmech-ilo'
a=pd.read_csv(files/'EIP_NEET_SEX_EDU_RT_A.csv.gz',low_memory=False)
b=pd.read_csv(files/'EIP_NEET_SEX_AGE_RT_A.csv.gz',low_memory=False)
a=a.query("sex=='SEX_T' and classif1=='EDU_AGGREGATE_TOTAL'")
b=b.query("sex=='SEX_T' and classif1=='AGE_YTHBANDS_Y15-24'")
m=a.merge(b,on=['ref_area','source','time'],suffixes=('_e','_a'),validate='1:1')
m['matched']=abs(m.obs_value_e-m.obs_value_a)<=.001
print('NEET age check',len(m),m.matched.sum())
m[['ref_area','source','time','matched']].to_csv(out/'neet_checks.csv',index=False)
annual=p[p.consistent].copy()
annual=annual.sort_values(['code','age','source','year'])
g=annual.groupby(['code','age','source'])
annual['annual_jump']=False
for variable in ['u_intermediate','u_advanced','e_intermediate','e_advanced','p_intermediate','p_advanced']:
    jump=g[variable].diff().abs().gt(20)&g.year.diff().eq(1)
    annual['annual_jump'] |= jump
print('large steps',annual[annual.annual_jump].groupby('age').size().to_dict())
annual[['code','source','age','year','annual_jump']].to_csv(out/'annual_flags.csv',index=False)
r=x[x.continuous&x.same_notes].copy()
r['jump']=False
for lag in range(5):
    m=annual[annual.annual_jump][['code','source','age','year']].assign(year=lambda d:d.year+lag)
    r['jump'] |= r.set_index(['code','source','age','year']).index.isin(m.set_index(['code','source','age','year']).index)&(r.horizon>lag)
r['valid_neet']=True
for lag in range(6):
    z=m
    valid=pd.read_csv(out/'neet_checks.csv').query("matched").rename(columns={'ref_area':'code','time':'year'})
    keys=valid.set_index(['code','source','year']).index
    r['valid_neet'] &= r.assign(year=r.year-lag).set_index(['code','source','year']).index.isin(keys)|(r.horizon<lag)
rows=[]
def report(z,tag,condition,measure):
    v=z.groupby(['code','year'])[measure].mean().groupby('code').mean()
    n=len(v)
    if n<5:return
    value=v.mean()
    ci=t.ppf(.975,n-1)*v.sem()
    estimates=(v.sum()-v)/(n-1)
    rows.append(dict(sample=tag,measure=measure,period=condition,systems=n,estimate=value,lo=value-ci,hi=value+ci,p=2*t.sf(abs(value/v.sem()),n-1),omission_min=estimates.min(),omission_max=estimates.max(),median=v.median()))
for (age,period,spec),g in r.groupby(['age','period','spec']):
    for label,q in [('all',g),('no jumps',g[~g.jump]),('without Russia',g[g.code!='RUS']),('LMIC',g[g.lmic])]:
        if spec=='neet':
            if label=='no jumps':continue
            report(q[q.valid_neet],label+' exact NEET',period,'change_gap_neet_intermediate')
        else:
            for var in ['u','e','p','unemp_pop']:
                report(q,f'{age} {label}',period,'change_gap_'+var+'_'+spec)
result=pd.DataFrame(rows)
test=result['sample'].str.endswith(' all')&result.period.eq('2019-24')&result.measure.isin(['change_gap_u_upper','change_gap_e_upper','change_gap_u_intermediate','change_gap_e_intermediate'])
result.loc[test,'holm']=multipletests(result.loc[test,'p'],method='holm')[1]
result.to_csv(out/'sensitivity.csv',index=False)
print(result.query("period=='2019-24' and measure in ['change_gap_u_upper','change_gap_e_intermediate'] and sample.str.contains('15-24')",engine='python').round(2).to_string(index=False)[:810])
print(result.query("period=='2019-24' and sample.str.endswith(' all') and measure in ['change_gap_u_upper','change_gap_u_intermediate','change_gap_e_intermediate']",engine='python')[['sample','measure','systems','estimate','holm']].round(3).to_string(index=False))
slopes=[]
for age,x in annual.groupby('age'):
    for stage in ['intermediate','upper']:
        z=x[x.exact] if stage=='upper' else x
        if z.empty:continue
        for key in ['u','e','p','unemp_pop']:
            y='gap_'+key+'_'+stage
            for period,lo,hi in [('2000-24',2000,2024),('2015-24',2015,2024)]:
                g=z[z.year.between(lo,hi)]
                effects=[]
                for (code,source),s in g.groupby(['code','source']):
                    cutoff=10 if lo==2000 else 6
                    if s.year.nunique()<cutoff:continue
                    beta=np.polyfit(s.year,s[y],1)[0]
                    effects.append(dict(code=code,source=source,slope=beta))
                if not effects:continue
                v=pd.DataFrame(effects).groupby('code').slope.mean()
                n=len(v)
                margin=t.ppf(.975,n-1)*v.sem()
                slopes.append(dict(age=age,stage=stage,measure=key,period=period,n=n,slope=v.mean(),lo=v.mean()-margin,hi=v.mean()+margin))
pd.DataFrame(slopes).to_csv(out/'slopes.csv',index=False)
