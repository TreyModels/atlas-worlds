"""Age-specific ILO checks on same-country same-source endpoints."""
import pandas as pd
import numpy as np
from pathlib import Path
from floor_cost import fit,p
cache=Path.home()/'overnight-research-local/massmech-ilo'
keys=['iso','source','year','age']
def read(name,code):
    f=cache/(code+'_SEX_AGE_EDU_NB_A.csv.gz')
    d=pd.read_csv(f,low_memory=False).rename(columns={'ref_area':'iso','time':'year','classif1':'age'})
    d=d[(d.sex=='SEX_T')&d.iso.isin(p.iso)&d.classif2.str.startswith('EDU_ISCED11_')&d.age.str.startswith('AGE_AGGREGATE_')].copy()
    d['level']=d.classif2.str.split('_').str[-1]
    d['age']=d.age.str.replace('AGE_AGGREGATE_','',regex=False)
    d=d[d.obs_value.notna()&~d.obs_status.isin(['U','B','M','I','P'])]
    d['notes']=d[['note_source','note_indicator','note_classif']].fillna('').agg('|'.join,axis=1)
    a=d.pivot(index=keys,columns='level',values='obs_value').add_prefix(name+'_')
    b=d.pivot(index=keys,columns='level',values='notes').add_prefix(name+'note_')
    return a.join(b)
d=read('pop','POP_XWAP').join(read('emp','EMP_TEMP')).join(read('paid','EES_TEES')).join(read('informal','EMP_NIFL')).reset_index()
d['known']=d.pop_TOTAL-d.pop_9.fillna(0)
d['error']=(d.filter(regex=r'^pop_(?:[0-9]|X)$').sum(axis=1)-d.pop_TOTAL).abs()/d.pop_TOTAL
d=d[(d.error<.005)&(d.pop_9.fillna(0)<.1*d.pop_TOTAL)].copy()
for k in [1,2,3]:
    d['spread'+str(k)]=100*(1-d[[f'pop_{i}' for i in range(1,k+1)]+['pop_X','pop_0']].fillna({'pop_X':0,'pop_0':0}).sum(axis=1,min_count=k+2)/d.known)
    for m in ['paid','emp','informal']:
        d[f'{m}rate{k}']=100*d[f'{m}_{k}']/d[f'pop_{k}']
d.to_csv('age_panel.csv',index=False)
out=[]
obs=[]
for k in [1,2,3]:
 for m in ['paid','emp','informal']:
    cols=[f'spread{k}',f'{m}rate{k}',f'pop_{k}',f'popnote_{k}',f'{m}note_{k}']
    x=d[keys+cols].dropna()
    x=x[x[f'{m}rate{k}'].between(0,100)]
    z=x.merge(x.assign(year=x.year-3),on=keys,suffixes=('','_e'))
    for col in cols[-2:]:z=z[z[col]==z[col+'_e']]
    z=z.rename(columns={cols[0]:'x0',cols[0]+'_e':'x1',cols[1]:'y0',cols[1]+'_e':'y1',cols[2]:'pop0',cols[2]+'_e':'pop1'})
    z['dx']=z.x1-z.x0
    z['dy']=z.y1-z.y0
    z['metric']=m
    z['level']=k
    obs.append(z)
    for age,g in z.groupby('age'):
        fit0=fit(g,'adjusted')
        if fit0:out.append(dict(age=age,level=k,metric=m,**fit0))
    # Same dates, same exposure, matched estimates across age groups.
    g=z[z.age=='YGE15']
    for other in ['Y25-54','Y15-24']:
        a=g.merge(z[z.age==other],on=keys[:3],suffixes=('','_age'))
        for label,values in [('all',a),('age',a.assign(y0=a.y0_age,dy=a.dy_age)),('own',a.assign(x0=a.x0_age,dx=a.dx_age,y0=a.y0_age,dy=a.dy_age))]:
            r=fit(values,'adjusted')
            if r:out.append(dict(age=other+'_'+label,level=k,metric=m,**r))
    # Four age bands, exact symmetric decomposition of overall rate change.
    a=z[z.age.isin(['Y15-24','Y25-54','Y55-64','YGE65'])].copy()
    a=a[a.groupby(keys[:3]).age.transform('size')==4]
    if len(a):
        a['u']=a.pop0/a.groupby(keys[:3]).pop0.transform('sum')
        a['v']=a.pop1/a.groupby(keys[:3]).pop1.transform('sum')
        a['mix']=(a.v-a.u)*(a.y0+a.y1)/2
        a['within']=(a.u+a.v)*a.dy/2
        a['start']=a.u*a.y0
        b=a.groupby(keys[:3])[['mix','within','start']].sum().reset_index().merge(g,on=keys[:3])
        b=b[(b.start-b.y0).abs()<.1]
        b=b[(b['mix']+b.within-b.dy).abs()<.1]
        for col in ['mix','within','dy']:
            r=fit(b.assign(dy=b[col]),'adjusted')
            if r:out.append(dict(age='decomp_'+col,level=k,metric=m,**r))
f=pd.DataFrame(out)
f.to_csv('age_results.csv',index=False)
pd.concat(obs).to_csv('age_windows.csv',index=False)
print(f.query("metric=='paid' and (level==3 or age=='Y25-54')").round(2).to_string(index=False))
print(f.query("level==3 and metric!='paid' and age in ['YGE15','Y25-54','Y15-24','decomp_mix','decomp_within']").round(2).to_string(index=False))
