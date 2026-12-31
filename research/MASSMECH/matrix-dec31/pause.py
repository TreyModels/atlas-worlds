from pathlib import Path
import pandas as pd,numpy as np
from scipy.stats import t
w=pd.read_csv('pause_windows.csv').query("stage=='upper'").copy()
s=pd.read_csv('school_base.csv.gz').query("stage=='upper'").set_index(['code','year'])
c=pd.read_csv('completion.csv').query("stage=='lower'").set_index(['code','year'])
def at(p,field,lag):
    return p[field].reindex(pd.MultiIndex.from_arrays([w.code,w.t+lag])).values
for j in [-6,-3,0,3]:
    for k in ['roll','age','staff']:
        w[k+str(j)]=at(s,k,j)
for k in ['roll','age','staff']:
    for label,i,j in [('prior',-6,-3),('middle',-3,0),('post',0,3)]:
        w[label+'_'+k]=100*np.log(w[k+str(j)]/w[k+str(i)])
        w[label+'_'+k+'_up']=100*(w[label+'_'+k]>0).where(w[label+'_'+k].notna())
assert np.allclose(w.post_roll,w.roll)
assert np.allclose(w.post_age,w.age)
w['pop_direction']=np.where(w.post_age>0,'growing','shrinking')
w['prior_direction']=np.where(w.middle_age>0,'growing','shrinking')
w['post_excess']=w.post_roll-w.post_age
w['prior_excess']=w.prior_roll-w.prior_age
w['middle_excess']=w.middle_roll-w.middle_age
for label,series,offset in [('aligned','modelled',4),('same_year','modelled',0),('survey','reported',0),('aligned_survey','reported',4)]:
    for lag in [-6,-3,0,3]:
        w[label+str(lag)]=at(c,series,lag+offset)
    for period,i,j in [('prior',-6,-3),('middle',-3,0),('post',0,3)]:
        a=w[label+str(i)]
        b=w[label+str(j)]
        w[period+'_'+label]=100*np.log(b.where(b>0)/a.where(a>0))
        w[period+'_residual_'+label]=w[period+'_excess']-w[period+'_'+label]
    w['predicted_'+label]=w.post_age+w['post_'+label]
    w['counterfactual_'+label]=w.roll0*np.exp(w['predicted_'+label]/100)
    w['additional_'+label]=w.roll3-w['counterfactual_'+label]
w.to_csv('histories.csv',index=False)
rng=np.random.default_rng(311226)
out=[]
for label in ['aligned','same_year','survey','aligned_survey']:
    for direction in ['all','growing','shrinking']:
        for group in ['pause','rise']:
            a=w[w.treated==(group=='pause')]
            if direction!='all':a=a[a.pop_direction==direction]
            for sample in ['all','growth']:
                q=a[a.roll>0] if sample=='growth' else a
                z=q.dropna(subset=['post_'+label]).copy()
                if z.empty:continue
                z['implied_up']=z['predicted_'+label]>0
                z['covers']=z['predicted_'+label]>=z.post_roll
                z['completion_up']=z['post_'+label]>0
                z['actual_up']=z.post_roll>0
                z['population_only']=z.post_age>0
                z['both_up']=z.actual_up&z.implied_up
                z['miss']=z.actual_up&~z.implied_up
                cols=['post_roll','post_age','post_'+label,'post_residual_'+label,'actual_up','implied_up','covers','completion_up','both_up','miss']
                m=z.groupby('code')[cols].mean()
                v=m.mean()
                row=dict(series=label,direction=direction,group=group,sample=sample,total_windows=len(q),windows=len(z),countries=len(m),actual_up=z.actual_up.sum(),predicted_up=z.implied_up.sum(),both_up=z.both_up.sum(),covers=z.covers.sum(),completion_up=z.completion_up.sum(),unmatched=len(q)-len(z),growth_rate=100*v.actual_up)
                row.update(dict(roll=v.post_roll,age=v.post_age,completion=v['post_'+label],residual=v['post_residual_'+label]))
                if sample=='growth':
                    a0=m.iloc[:,:4].values
                    boot=a0[rng.integers(len(m),size=(5000,len(m)))].mean(1)
                    for j,key in enumerate(['age','completion','residual'],1):
                        row[key+'_share']=100*row[key]/row['roll']
                        row[key+'_lo'],row[key+'_hi']=np.quantile(100*boot[:,j]/boot[:,0],[.025,.975])
                out.append(row)
f=pd.DataFrame(out)
f.to_csv('decomposition.csv',index=False)
print(f.query("group=='pause' and sample=='growth'")[['series','direction','windows','countries','roll','age','completion','residual','age_share','completion_share','completion_lo','completion_hi','predicted_up','covers']].round(1).to_string(index=False))
print(w.groupby(['treated','pop_direction']).agg(n=('code','size'),c=('code','nunique'),growth=('roll_grows','mean')))
