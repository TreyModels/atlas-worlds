"""Prepare municipal events without releasing the underlying municipal observations."""
from pathlib import Path
import hashlib
import zipfile
import pandas as pd
import numpy as np
import sys
root=Path(sys.argv[1]) if len(sys.argv)>1 else Path.home()/'overnight-research-local/district-cohorts-dec26'
file=root/'brazil.zip'
assert hashlib.sha256(file.read_bytes()).hexdigest()=='21d583ebe9c1e2265abff2a2beab3622db379c033d9d0f29b0b9b5a7d7cede68'
cols=['ano','statenum','codmunic6','active','private','staff','rooms_used','fill_in','enrollment8','enrolmentyr1','enrolment_total','fem_14','male_14','fem_15','male_15','fem_16','male_16','fem_17','male_17','education','totalspending','mis_education','mis_totalspending','pop_total']
with zipfile.ZipFile(file) as z:
    fname=next(f for f in z.namelist() if f.endswith('koppensteiner_matheson_data.dta'))
    with z.open(fname) as r:d=pd.read_stata(r,convert_categoricals=False,columns=cols)
d=d.rename(columns={'codmunic6':'unit','statenum':'state','ano':'year','enrolmentyr1':'entry','enrollment8':'grade8','rooms_used':'rooms'}).sort_values(['unit','year'])
d[['year','unit','state']]=d[['year','unit','state']].astype(int)
assert not d.duplicated(['unit','year']).any()
assert d.unit.nunique()==4884 and d.groupby('unit').size().eq(15).all()
assert d.groupby('unit').state.nunique().eq(1).all()
assert d.groupby('unit').year.diff().dropna().eq(1).all()
d['later']=d.enrolment_total-d.entry
for age in range(14,18):
    d['age'+str(age)]=d['male_'+str(age)]+d['fem_'+str(age)]
d['age_later']=d.age16+d.age17
d['entryrate']=100*d.entry/d.age15
d['grade8rate']=100*d.grade8/d.age14
d['laterrate']=100*d.later/d.age_later
d['spend']=100*np.log(d.education.where(d.education>0)/d.pop_total.where(d.pop_total>0))
d['share']=100*d.education/d.totalspending.where(d.totalspending>0)
d['fiscal']=d.mis_education.ne(1)&d.mis_totalspending.ne(1)&d.spend.notna()&d.share.notna()
d['valid']=d.private.eq(0)&d.fill_in.eq(0)&d.age14.gt(0)&d.age15.gt(0)&d.age_later.gt(0)
d['popjump']=d.groupby('unit').pop_total.pct_change(fill_method=None).abs().gt(.15)
d['never2']=d.groupby('unit').active.transform(lambda x:~x.ge(2).cummax())
d['future2']=(d.fill_in.eq(0)&d.active.eq(2)&d.private.eq(0)).groupby(d.unit).transform(lambda x:x.iloc[::-1].cummax().iloc[::-1])
d=d.set_index(['unit','year'],verify_integrity=True)
g=d.groupby(level=0)
def at(k,j):return g[k].shift(-j)
def every(key,years,value):
    return pd.concat([at(key,j).eq(value) for j in years],axis=1).all(axis=1)
base=every('valid',range(-3,4),True)&every('active',range(-3,0),1)
base &= d.index.get_level_values('year').isin(range(2001,2008))
a=d[['state']].copy()
a['treated']=d.active.eq(2).astype(int)
a['sustained']=every('active',range(0,4),2)|every('active',range(0,4),1)
a['prior_new']=at('never2',-1)
a['later_control']=at('future2',4).eq(True)
a['financial']=every('fiscal',range(-3,0),True)
a['stable_pop']=every('popjump',range(-2,4),False)
a['valid_counts']=pd.concat([at(k,j).ge(0) for k in ['entry','grade8','later','staff','rooms'] for j in range(-3,4)],axis=1).all(axis=1)
for k in ['entry','grade8','later','entryrate','grade8rate','laterrate','age14','age15','age_later','staff','rooms','spend','share']:
    a[k+'_initial']=at(k,-1)
    a[k+'_prior']=at(k,-1)-at(k,-3)
    a[k+'_early']=at(k,-2)-at(k,-3)
    a[k+'_latepre']=at(k,-1)-at(k,-2)
    for j in [0,1,3]:a[k+'_post'+str(j)]=at(k,j)-at(k,-1)
a=a[base&d.active.isin([1,2])&a.valid_counts].reset_index()
a['cell']=a.state*10000+a.year
rows=[]
for key,sub in [('main',a[a.sustained]),('first',a[a.sustained&a.prior_new]),('unrestricted',a),('later',a[a.sustained & (a.treated.eq(1)|a.later_control)]),('finance',a[a.sustained&a.financial]),('stable_pop',a[a.sustained&a.stable_pop])]:
    v=sub[sub.groupby('cell').treated.transform('nunique').eq(2)].copy()
    v['sample']=key
    v['w']=np.where(v.treated.eq(1),1,v.groupby('cell').treated.transform('sum')/v.groupby('cell').treated.transform(lambda x:(1-x).sum()))
    weights=v.groupby(['cell','treated']).w.sum().unstack()
    assert np.allclose(weights[0],weights[1])
    print(key,'eligible',sub.treated.sum(),'common',v.treated.sum(),'control areas',v.loc[v.treated==0,'unit'].nunique(),'states',v.state.nunique())
    rows.append(v)
r=pd.concat(rows,ignore_index=True)
assert not r.duplicated(['sample','unit','year']).any()
r.to_csv('internal.csv',index=False)
support=r.groupby(['sample','year','treated']).agg(windows=('unit','size'),areas=('unit','nunique'),states=('state','nunique'),weight=('w','sum')).reset_index()
support.to_csv('support.csv',index=False)
summary=[]
for key,sub in r.groupby('sample'):
    t=sub[sub.treated.eq(1)]
    c=sub[sub.treated.eq(0)]
    summary.append(dict(sample=key,openers=len(t),controls=c.unit.nunique(),control_windows=len(c),states=t.state.nunique(),cells=t.cell.nunique(),prior_multiple=t.prior_new.eq(False).sum(),financial=t.financial.sum()))
pd.DataFrame(summary).to_csv('samples.csv',index=False)
a=r[(r['sample']=='main')&r.treated.eq(1)]
capacity=[]
for j in [0,1,3]:
    rooms=a['rooms_post'+str(j)]>0
    staff=a['staff_post'+str(j)]>0
    capacity.append(dict(year=j,openers=len(a),rooms=rooms.sum(),staff=staff.sum(),both=(rooms&staff).sum(),neither=(~rooms&~staff).sum(),one_only=(rooms^staff).sum()))
pd.DataFrame(capacity).to_csv('capacity.csv',index=False)
