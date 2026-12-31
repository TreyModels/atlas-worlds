"""Fixed-support decomposition for municipal school expansion. Supply a private
internal.csv from the Brazil replication. The outputs contain aggregates only."""
from pathlib import Path
import sys
import numpy as np,pandas as pd
from scipy.stats import t
from scipy.sparse import csr_matrix
from scipy.linalg import eigh
from statsmodels.stats.multitest import multipletests
src=Path(sys.argv[1]) if len(sys.argv)>1 else Path('../brazil/internal.csv')
d=pd.read_csv(src).query("sample=='main'").copy()
def count(k,j):
    base=d[k+'_initial']
    if j==-1:return base
    if j==-3:return base-d[k+'_prior']
    if j==-2:return base-d[k+'_latepre']
    if j in (0,1,3):return base+d[k+'_post'+str(j)]
    raise ValueError(j)
years=[-3,-2,-1,0,1,3]
vars={}
for j in years:
    pupils=count('entry',j)+count('later',j)
    rooms=count('rooms',j)
    staff=count('staff',j)
    p8=count('grade8',j)
    age=count('age14',j)
    vars[j]=pd.DataFrame(dict(pupils=pupils,rooms=rooms,staff=staff,per_room=pupils/rooms,per_staff=pupils/staff,staff_per_room=staff/rooms,grade8=p8,grade8rate=100*p8/age,age14=age))
# Recover year two counts directly from the private archive for the complete
# support check and annual comparisons. The archive hash is checked by panel.py.
import zipfile,hashlib
srcdir=Path(sys.argv[2]) if len(sys.argv)>2 else Path.home()/'overnight-research-local/district-cohorts-dec26'
zipfile_name=srcdir/'brazil.zip'
assert hashlib.sha256(zipfile_name.read_bytes()).hexdigest()=='21d583ebe9c1e2265abff2a2beab3622db379c033d9d0f29b0b9b5a7d7cede68'
with zipfile.ZipFile(zipfile_name) as z:
    path=next(f for f in z.namelist() if f.endswith('koppensteiner_matheson_data.dta'))
    with z.open(path) as f:
        data=pd.read_stata(f,convert_categoricals=False,columns=['codmunic6','ano','enrolment_total','staff','rooms_used','enrollment8','male_14','fem_14'])
data=data.set_index(['codmunic6','ano'],verify_integrity=True)
a=data.reindex(pd.MultiIndex.from_arrays([d.unit,d.year+2])).set_axis(d.index)
pupils=a.enrolment_total
rooms=a.rooms_used
staff=a.staff
p8=a.enrollment8
age=a.male_14+a.fem_14
vars[2]=pd.DataFrame(dict(pupils=pupils,rooms=rooms,staff=staff,per_room=pupils/rooms,per_staff=pupils/staff,staff_per_room=staff/rooms,grade8=p8,grade8rate=100*p8/age,age14=age))
mask=pd.concat([z[['pupils','staff','rooms']].gt(0).all(axis=1) for z in vars.values()],axis=1).all(axis=1)
q=d.loc[mask].copy()
q=q[q.groupby('cell').treated.transform('nunique').eq(2)].copy()
q['w']=np.where(q.treated==1,1,q.groupby('cell').treated.transform('sum')/q.groupby('cell').treated.transform(lambda v:(1-v).sum()))
w=q.groupby(['cell','treated']).w.sum().unstack()
assert np.allclose(w[0],w[1])
for j in vars:vars[j]=vars[j].loc[q.index]
print('selected',len(q),'openers',q.treated.sum(),'controls',q.loc[q.treated.eq(0),'unit'].nunique(),'states',q.state.nunique())
summary=pd.DataFrame([dict(openers=q.treated.sum(),control_windows=sum(1-q.treated),controls=q.loc[q.treated.eq(0),'unit'].nunique(),states=q.state.nunique(),cells=q.cell.nunique(),dropped_openers=d.treated.sum()-q.treated.sum())])
summary.to_csv('support.csv',index=False)
years=[-3,-2,-1,0,1,2,3]
def changes(a,b):
    x=vars[a]
    y=vars[b]
    result=100*np.log(y[['pupils','rooms','staff','per_room','per_staff','staff_per_room']]/x[['pupils','rooms','staff','per_room','per_staff','staff_per_room']])
    for k in ['grade8','grade8rate','age14']:result[k]=y[k]-x[k]
    assert np.allclose(result.pupils,result.rooms+result.per_room)
    assert np.allclose(result.pupils,result.staff+result.per_staff)
    return result
def counts(x,label):
    rows=[]
    for k,v in q.groupby('treated'):
        s=x.loc[v.index]
        for metric in ['rooms','staff','pupils','per_room','per_staff','both','neither']:
            active=(s.rooms.gt(0)&s.staff.gt(0)) if metric=='both' else (s.rooms.le(0)&s.staff.le(0)) if metric=='neither' else s[metric].gt(0)
            rows.append(dict(period=label,treated=k,measure=metric,windows=len(v),positive=active.sum(),weighted_pct=100*np.average(active,weights=v.w)))
    return rows
rows=[]
for j in range(0,4):
    rows.extend(counts(changes(j-1,j),'annual '+str(j)))
    rows.extend(counts(changes(-1,j),'cumulative '+str(j)))
all4=pd.concat([changes(-1,j)[['rooms','staff']].gt(0).all(axis=1) for j in range(4)],axis=1).all(axis=1)
for k,v in q.groupby('treated'):
    rows.append(dict(period='all four above baseline',treated=k,measure='both',windows=len(v),positive=all4.loc[v.index].sum(),weighted_pct=100*np.average(all4.loc[v.index],weights=v.w)))
pd.DataFrame(rows).to_csv('capacity.csv',index=False)
# Use the same single-contrast CR2 implementation as the parent study.
sys.path.insert(0,str(Path(__file__).resolve().parent.parent/'brazil'))
import cluster
Z=q.copy()
Y={}
for a,b in [(-3,-2),(-2,-1),(-1,0),(-1,1),(-1,3)]:
    v=changes(a,b)
    for k in v:Y[(a,b,k)]=v[k]
for j in [-3,-1]:
    for k in ['grade8','grade8rate','age14']:Y[(j,j,k)]=vars[j][k]
outputs=[]
for key in ['unit','state']:
    X,A,M,df=cluster.setup(Z,[],key)
    D=np.column_stack(list(Y.values()))
    B=A@D
    se=np.sqrt(((M@(D-X@B))**2).sum(axis=0))
    for i,(a,b,k) in enumerate(Y):
        if key=='state' and a!=-1:continue
        val=B[0,i];s=se[i];width=t.ppf(.975,df)*s
        outputs.append(dict(start=a,end=b,measure=k,cluster=key,estimate=val,lo=val-width,hi=val+width,p=2*t.sf(abs(val/s),df),df=df))
r=pd.DataFrame(outputs)
r['holm']=multipletests(r.p,method='holm')[1]
r.to_csv('estimates.csv',index=False)
print(r.query("cluster=='unit' and start==-1 and end==1").round(3).to_string(index=False))
