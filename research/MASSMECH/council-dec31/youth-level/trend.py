"""Compare earlier and later annual education-specific gaps on the same systems."""
from pathlib import Path
import pandas as pd
import numpy as np
from scipy.stats import t
from statsmodels.stats.multitest import multipletests
out=Path(__file__).resolve().parent
d=pd.read_csv(out/'panel.csv.gz')
a=d[d.consistent].copy()
x=pd.read_csv(out/'annual_flags.csv')
a=a.merge(x,on=['code','year','age','source'],validate='1:1')
rows=[]
for (code,age,source),v in a.groupby(['code','age','source']):
    for label in ['intermediate','upper']:
        z=v if label=='intermediate' else v[v.exact]
        for period,lo,hi in [('early',2005,2014),('late',2015,2024)]:
            w=z[z.year.between(lo,hi)]
            if len(w)<6 or (w.year.max()-w.year.min())<6:continue
            if w.note_intermediate.nunique(dropna=False)>1 or w.note_advanced.nunique(dropna=False)>1:continue
            row={'code':code,'age':age,'source':source,'education':label,'period':period,'windows':len(w),'jump':w.annual_jump.any(),'lmic':w.lmic.iloc[0]}
            for key in ['u','e','p','unemp_pop']:
                gap=w['gap_'+key+'_'+label]
                row[key]=np.polyfit(w.year,gap,1)[0]
            rows.append(row)
q=pd.DataFrame(rows)
m=q[q.period=='early'].merge(q[q.period=='late'],on=['code','age','source','education','lmic'],suffixes=('_early','_late'),validate='1:1')
m.to_csv(out/'paired_trends.csv',index=False)
r=[]
for (age,stage),g in m.groupby(['age','education']):
    for k in ['u','e','p','unemp_pop']:
        for tag,z in [('all',g),('no jumps',g[~(g.jump_early|g.jump_late)]),('LMIC',g[g.lmic])]:
            v=z.groupby('code')[[k+'_early',k+'_late']].mean()
            n=len(v)
            if n<5:continue
            delta=v[k+'_late']-v[k+'_early']
            ci=t.ppf(.975,n-1)*delta.sem()
            r.append(dict(age=age,stage=stage,measure=k,sample=tag,n=n,early=v[k+'_early'].mean(),late=v[k+'_late'].mean(),difference=delta.mean(),lo=delta.mean()-ci,hi=delta.mean()+ci,p=2*t.sf(abs(delta.mean()/delta.sem()),n-1)))
z=pd.DataFrame(r)
a=z['sample'].eq('all')&z.measure.isin(['u','e'])
z.loc[a,'holm']=multipletests(z.loc[a,'p'],method='holm')[1]
z.to_csv(out/'paired_trend_results.csv',index=False)
print(z.loc[a].round(3).to_string(index=False))
