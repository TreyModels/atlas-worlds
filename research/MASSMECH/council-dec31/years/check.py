"""Sensitivity of the direct count result and the timing of upper growth."""
from pathlib import Path
import pandas as pd
import numpy as np
from scipy.optimize import linear_sum_assignment
from scipy.stats import t
out=Path(__file__).resolve().parent
d=pd.read_csv(out/'windows.csv.gz').query("h==3 and flat")
fields=['code','year']
matches=[]
for ed,g in d.groupby('edition'):
    v=g[g.upper_stable].dropna(subset=['upper_before','upper_now','upper_age_growth','upper_growth','upper_current','net0'])
    for spec in ['base','timing','same_country']:
        a=v[v.gain].reset_index(drop=True)
        b=v[v.small].reset_index(drop=True)
        valid=np.ones((len(a),len(b)),dtype=bool)
        cost=np.zeros_like(valid,dtype=float)
        rules={'year':4,'net0':10,'upper_current':15,'upper_age_growth':5}
        if spec!='base':rules.update(upper_now=10,upper_before=10)
        for key,limit in rules.items():
            delta=(a[key].to_numpy()[:,None]-b[key].to_numpy()[None,:])/limit
            valid&=abs(delta)<=1
            cost+=delta**2
        if spec=='same_country':
            valid&=a.code.to_numpy()[:,None]==b.code.to_numpy()[None,:]
        else:
            valid&=a.code.to_numpy()[:,None]!=b.code.to_numpy()[None,:]
        cost=np.column_stack([np.where(valid,cost,2000),np.full((len(a),len(a)),1000)])
        i,j=linear_sum_assignment(cost)
        ok=j<len(b)
        lhs=a.iloc[i[ok]].reset_index(drop=True)
        rhs=b.iloc[j[ok]].reset_index(drop=True)
        if not len(lhs):continue
        x=pd.concat([lhs,rhs.add_prefix('ctrl_')],axis=1)
        x['spec']=spec
        for term in ['upper_rise','upper_growth','upper_gross_change','upper_now','net0','upper_current','upper_age_growth','upper_before']:
            x['gap_'+term]=x[term]-x['ctrl_'+term]
        matches.append(x)
        m=x.groupby('code')[['gap_upper_rise','gap_upper_growth','gap_upper_gross_change','gap_upper_now','gap_net0']].mean()
        print(ed,spec,len(x),len(m),m.mean().round(2).to_dict())
m=pd.concat(matches,ignore_index=True)
m.to_csv(out/'matches.csv',index=False)
p=d[d.gain].copy()
a=p[p.edition=='feb'].merge(p[p.edition=='nov'],on=fields,suffixes=('_f','_n'),validate='1:1')
print('common',len(a),a.code.nunique())
for suffix in ['_f','_n']:
    k=['prepeat','pnonrepeat','pany','proll','dnet']
    print(suffix,a.groupby('code')[[col+suffix for col in k]].mean().mean().round(2).to_dict())
same=a[a.upper_stable_f&a.upper_stable_n]
print('same upper',len(same),same.code.nunique(),same.groupby('code')[['upper_rise_f','upper_rise_n','upper_growth_f','upper_growth_n']].mean().mean().round(2).to_dict())
print('nominal progression')
for ed,g in p.groupby('edition'):
    for name,z in [('all',g),('clean',g[g.clean]),('general',g[g.aligned])]:
        print(ed,name,len(z),z.code.nunique(),(z.droll>0).sum(),(z.dnonrepeat>0).sum(),(z.drepeat>0).sum())
    q=g[g.upper_stable].dropna(subset=['upper_before','upper_now','upper_later'])
    print('upper timing',ed,q.groupby('code')[['upper_before','upper_now','upper_growth','upper_later']].mean().mean().round(2).to_dict())
