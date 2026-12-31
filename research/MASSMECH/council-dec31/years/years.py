"""Compare attendance, repetition and progression on common dates."""
from pathlib import Path
import numpy as np
import pandas as pd
from scipy.stats import t
import statsmodels.api as sm
out=Path(__file__).resolve().parent
a=pd.read_csv(out/'annual.csv.gz',low_memory=False)
j=pd.read_csv(out.parent/'joint/panel.csv.gz').query("stage=='upper'")
c=pd.read_csv(out.parent/'completion/uis.csv').query("stage=='lower'").set_index(['code','year'])
assert c.index.is_unique
all_rows=[]
for ed,z in a.groupby('edition'):
    z=z.set_index(['code','year']).sort_index()
    y=j[j.edition==ed].set_index(['code','year']).sort_index()
    assert z.index.is_unique and y.index.is_unique
    for h in [3,1]:
        x=z.reset_index()[['code','year','duration','entry','age','net','roll','repeat','any','nonrepeat','full_trace','direct_ok','clean_direct','match_total','last_grade','new1','rate']].copy()
        def at(v,k):
            return v.reindex(pd.MultiIndex.from_arrays([x.code,x.year+k])).to_numpy()
        x['edition']=ed
        x['h']=h
        x['stable']=True
        x['clean']=True
        x['complete']=True
        x['aligned']=True
        for k in range(-h,1):
            x['stable'] &= (x.entry==at(z.entry,k))&(x.duration==at(z.duration,k))
            x['clean'] &= at(z.clean_direct,k)==True
            x['complete'] &= at(z.direct_ok,k)==True
            x['aligned'] &= at(z.match_total,k)==True
        x['eligible']=x.stable&x.complete&x.duration.between(2,6)
        x=x[x.eligible].copy()
        x['age0']=at(z.age,-h)
        for col in ['net','roll','age','repeat','any','nonrepeat','new1','last_grade','rate']:
            x[col+'0']=at(z[col],-h)
            x['d'+col]=x[col]-x[col+'0']
            if col in ['roll','age','repeat','any','nonrepeat','new1','last_grade']:
                x['p'+col]=100*x['d'+col]/x.age0
        x['demographic']=100*(x.age/x.age0-1)
        x['gain']=x.dnet>=3
        x['small']=x.dnet.abs()<=1
        x['flat']=x.demographic.abs()<=3
        x['tight']=x.demographic.abs()<=1
        x['rise']=x.dnet>1
        x['direct']=x['pnonrepeat']+x['prepeat']
        assert np.allclose(x.direct,x.proll)
        x['repeater_share']=100*x.repeat/x.roll
        x['repeater_share0']=100*x.repeat0/x.roll0
        x['dshare']=x.repeater_share-x.repeater_share0
        x['any_rise']=100*(x.dany>0)
        x['other_rise']=100*(x.dnonrepeat>0)
        x['repeat_rise']=100*(x.drepeat>0)
        x['repeat_only']=100*((x.drepeat>0)&(x.dnonrepeat<=0)&(x.droll>0))
        x['repeat_majority']=100*((x.drepeat>x.droll/2)&(x.droll>0))
        x['trace']=x.full_trace&at(z.full_trace,-h).astype(bool)
        x['last_t']=x.year+x.duration-1
        x['next_t']=x.year+x.duration
        x['trace']=x.trace&(at(z.full_trace,x.duration-1)==True)&(at(z.full_trace,x.duration-1-h)==True)
        x['final']=at(z.last_grade,x.duration-1)
        x['final0']=at(z.last_grade,x.duration-1-h)
        x['trace'] &= x[['final','final0','new1','new10']].gt(0).all(axis=1)
        for k in range(1,7):
            required=x.duration.ge(k)
            x['trace'] &= ~required|((at(z.entry,k-1)==x.entry)&(at(z.duration,k-1)==x.duration))
        x['final_change']=100*(x.final-x.final0)/x.age0
        x['first_change']=100*(x.new1-x.new10)/x.age0
        x['fixed']=x.final0/x.new10*x.new1
        x['fixed_change']=100*(x.fixed-x.final0)/x.age0
        x['excess']=x.final_change-x.fixed_change
        x['final_rise']=100*(x.final>x.final0)
        x['first_rise']=100*(x.new1>x.new10)
        x['new_progress']=100*(x.final>x.fixed)
        x['upper_stable']=True
        for k in range(-h,1):
            x['upper_stable'] &= (at(y.entry,x.duration+k)==x.entry+x.duration)&(at(y.duration,x.duration+k)==at(y.duration,x.duration))
        x['upper_stable'] &= at(y.duration,x.duration)>0
        for k in range(1,7):
            x['upper_stable'] &= (x.duration<k)|((at(z.entry,k-1)==x.entry)&(at(z.duration,k-1)==x.duration))
        x['upper0']=at(y.roll,x.duration-h)
        x['upper']=at(y.roll,x.duration)
        x['upper_net0']=at(y.net,x.duration-h)
        x['upper_net']=at(y.net,x.duration)
        x['upper_age0']=at(y.age,x.duration-h)
        x['upper_age']=at(y.age,x.duration)
        x['upper_stable'] &= x[['upper0','upper','upper_age0','upper_age']].gt(0).all(axis=1)
        x['upper_growth']=100*np.log(x.upper/x.upper0)
        x['upper_age_growth']=100*np.log(x.upper_age/x.upper_age0)
        x['upper_gross_change']=100*(x.upper/x.upper_age-x.upper0/x.upper_age0)
        x['upper_net_change']=x.upper_net-x.upper_net0
        x['upper_rise']=100*(x.upper>x.upper0)
        x['upper_net_ok']=(at(y.valid,x.duration)==True)&(at(y.valid,x.duration-h)==True)
        x['upper_now']=100*np.log(at(y.roll,0)/at(y.roll,-h))
        x['upper_before']=100*np.log(at(y.roll,-h)/at(y.roll,-2*h))
        x['upper_net_before']=at(y.net,-h)-at(y.net,-2*h)
        x['upper_net_now']=at(y.net,0)-at(y.net,-h)
        x['upper_current']=at(y.gross,0)
        x['upper_prior_gross']=at(y.gross,-h)
        x['upper_now_rise']=100*(x.upper_now>0)
        x['upper_before_rise']=100*(x.upper_before>0)
        x['same_age']=x.upper_age_growth.abs().le(100*np.log(1.03))
        x['upper_later']=100*np.log(at(y.roll,h)/at(y.roll,0))
        x['upper_later_rise']=100*(x.upper_later>0)
        x['earlier_gross']=100*(at(z.roll,-h)/at(z.age,-h)-at(z.roll,-2*h)/at(z.age,-2*h))
        x['earlier_net']=x.net0-at(z.net,-2*h)
        x['earlier_upper']=100*np.log(x.upper0/at(y.roll,x.duration-2*h))
        for col in ['reported','modelled']:
            x[col+'_change']=at(c[col],4)-at(c[col],4-h)
        all_rows.append(x)
data=pd.concat(all_rows,ignore_index=True)
data.to_csv(out/'windows.csv.gz',index=False,compression={'method':'gzip','mtime':0})
for (ed,h),g in data.groupby(['edition','h']):
    print(ed,h,'direct',len(g),g.code.nunique(),'flat',g.flat.sum(),'trace',g.trace.sum(),'flat trace',(g.trace&g.flat).sum(),'gain trace',(g.trace&g.gain).sum(),'net gains',(g.gain&g.flat).sum())
