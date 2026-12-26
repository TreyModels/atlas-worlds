"""Estimate both temporal directions on identical windows. All point estimates average 100 fits."""
from pathlib import Path
import sys
import numpy as np
import pandas as pd
from scipy.linalg import qr
from scipy.stats import t

here=Path(__file__).resolve().parent
archive=here.parent/'observed-audit'
sys.path.insert(0,str(archive))
from pooling import pool

panel=pd.read_csv(here/'source.csv.gz')
years=np.arange(panel.year.min(),panel.year.max()+1)
codes=np.array(sorted(panel.code.unique()))
M=100
def wide(name):
    return panel.pivot(index='code',columns='year',values=name).reindex(index=codes,columns=years).to_numpy()
def positive(name):
    a=wide(name)
    return np.where(a>0,a,np.nan)
def draw_array(path,shift=0):
    with np.load(path) as f:
        shape=(len(codes),len(years))
        a=np.full((*shape,M),np.nan)
        reported=np.zeros(shape,dtype=bool)
        ii=pd.Index(codes).get_indexer(f['codes'])
        vals=f['values'];flag=f['reported'];yy=f['years']-shift
        for n,i in enumerate(ii):
            if i<0:continue
            seen=yy[flag[n]]
            if not len(seen):continue
            for j,y in enumerate(yy):
                if y not in years:continue
                right=np.searchsorted(seen,y)
                if not flag[n,j] and (right==0 or right==len(seen) or seen[right]-seen[right-1]>10):continue
                a[i,y-years[0]]=vals[n,j]
                reported[i,y-years[0]]=flag[n,j]
    return a,reported

def measured(x):
    return x[:,:,None],np.isfinite(x)
def reported_only(pair):
    return np.where(pair[1][:,:,None],pair[0],np.nan),pair[1]
def intake(path):
    a,flags=draw_array(path)
    return 100*np.log(a*positive('primary_age')[:,:,None]/100),flags

original=intake(archive/'draws/primary-gross-intake.npz')
ageonly=intake(here/'draws/intake_age_only.npz')
roll=measured(100*np.log(positive('lower_roll')))
staff=measured(100*np.log(positive('lower_staff')))
sd,sf=draw_array(here/'draws/staff.npz')
staff_filled=(100*np.log(sd),sf)
completion=draw_array(here/'draws/completion.npz',4)
chart=draw_array(archive/'draws/CR.1-chart.npz',4)
ages=np.stack([100*np.log(positive(x)) for x in ['primary_age','lower_age']],axis=-1)
ii,tt=np.meshgrid(np.arange(len(codes)),np.arange(3,len(years)-3),indexing='ij')
base=pd.DataFrame(dict(i=ii.ravel(),t=tt.ravel()))
def keep_rows(rows,arrays,gap):
    d=rows[rows.t+gap+3<len(years)].copy()
    i=d.i.to_numpy()[:,None]
    ends=d.t.to_numpy()[:,None]+np.array([-3,0,gap,gap+3])
    sel=np.isfinite(ages[i,ends]).all(axis=(1,2))
    for arr in arrays:
        sel &= np.isfinite(arr[0][i,ends,0]).all(axis=1)
    d=d[sel]
    return d[d.groupby('i').i.transform('size')>=2].copy()

base=keep_rows(base,[original,roll],0)
assert (len(base),base.i.nunique())==(1275,111)
base['code']=codes[base.i];base['anchor']=years[base.t]
base[['code','anchor']].to_csv(here/'original_windows.csv',index=False)
estimates=[];ledgers=[];timing_scores={}
def perform(name,primary,secondary,rows,gap,units='flow',prior=True):
    rows=keep_rows(rows,[primary,secondary],gap)
    if rows.empty:return
    ti=rows.t.to_numpy()[:,None]+np.array([-3,0,gap,gap+3])
    ix=rows.i.to_numpy()[:,None]
    A=primary[0][ix,ti];B=secondary[0][ix,ti];ages_at=ages[ix,ti]
    n=len(rows);group,groups=pd.factorize(rows.code,sort=True);g=len(groups)
    flags=pd.get_dummies(rows[['code','anchor']].astype(str),drop_first=True,dtype=float)
    C=np.column_stack([np.ones(n),flags,ages_at[:,1]-ages_at[:,0],ages_at[:,3]-ages_at[:,2]])
    Q,R,_=qr(C,mode='economic',pivoting=True)
    k=sum(abs(R.diagonal())>1e-8);Q=Q[:,:k]
    filled_A=(~primary[1][ix,ti]).any(axis=1);filled_B=(~secondary[1][ix,ti]).any(axis=1)
    ledgers.append(rows[['code','anchor']].assign(test=name,gap=gap,primary_imputed=filled_A,secondary_imputed=filled_B))
    base_info=dict(test=name,systems=g,windows=n,first=rows.anchor.min(),last=rows.anchor.max(),gap=gap,
                   primary_imputed_windows=filled_A.sum(),secondary_imputed_windows=filled_B.sum())
    if g<4 or n<=k+5:
        estimates.append(dict(**base_info,direction='unestimable'))
        return
    def absorb(v):return v-Q@(Q.T@v)
    def decompose(a):
        return [absorb(v) for v in [a[:,0],a[:,1]-a[:,0],a[:,3]-a[:,2]]]
    av,bv=decompose(A),decompose(B)
    def pick(v,m):return v[:,m%v.shape[1]]
    runs={key:[] for key in ['primary_first','secondary_first','difference']}
    timing_draws=[]
    for m in range(M):
        pair=[]
        for direction,early,late in [('primary_first',av,bv),('secondary_first',bv,av)]:
            predictor=pick(early[1],m);outcome=pick(late[2],m)
            controls=[pick(early[0],m),pick(late[0],m)]
            if prior:controls.append(pick(late[1],m))
            z=np.stack(controls,axis=1)
            xy=np.column_stack([predictor,outcome])
            coeff,_,rank,_=np.linalg.lstsq(z,xy,rcond=None)
            x,y=(xy-z@coeff).T
            adj=np.sqrt(g/(g-1)*(n-1)/(n-k-rank-1))
            beta=x@y/(x@x)
            xb=x/np.linalg.norm(x);yb=y/np.linalg.norm(y);r=xb@yb
            score=adj*np.bincount(group,weights=xb*yb-r*(xb*xb+yb*yb)/2)
            sb=adj*np.bincount(group,weights=x*(y-beta*x)/(x@x))
            runs[direction].append([beta,sb@sb,np.arctanh(r),(score@score)/(1-r*r)**2])
            pair.append((r,score))
        diff=pair[0][0]-pair[1][0];scores=pair[0][1]-pair[1][1]
        runs['difference'].append([diff,scores@scores])
        if name in ['roll_gap_same_anchors','roll_gap','staff_gap_same_anchors','staff_gap']:
            timing_draws.append(pair)
    if timing_draws:timing_scores[name]=(groups,timing_draws)
    def pooled(b,v):
        value,se,df,frac,mc=pool(b,v,g);hw=t.ppf(.975,df)*se
        return np.array([value,value-hw,value+hw]),2*t.sf(abs(value/se),df),frac,mc
    for direct,a in runs.items():
        a=np.asarray(a);b,p,frac,mc=pooled(a[:,0],a[:,1])
        row=dict(**base_info,direction=direct,p=p,missing_variance=frac,mc_se=mc)
        if direct=='difference':
            row.update(zip(['r','r_low','r_high'],b))
        else:
            z,_,_,_=pooled(a[:,2],a[:,3]);row.update(zip(['r','r_low','r_high'],np.tanh(z)))
            if units=='completion' and direct=='secondary_first':
                natural=b*(100*np.log(1.1)); unit='completion percentage points per 10% greater secondary growth factor'
            elif units=='completion':
                natural=100*np.expm1(.1*b);unit='secondary percent per 10 percentage points more completion growth'
            else:
                natural=100*np.expm1(np.log(1.1)*b);unit='percent per 10% greater earlier growth factor'
            row.update(zip(['effect','low','high'],natural));row.update(unit=unit,slope=b[0])
        estimates.append(row)

for label,secondary in [('roll',roll),('staff',staff)]:
    perform(label,original,secondary,base,0)
    adjacent=keep_rows(base,[original,secondary],0)
    matched=keep_rows(adjacent,[original,secondary],2)
    perform(label+'_gap_same_anchors',original,secondary,matched,0)
    perform(label+'_gap',original,secondary,matched,2)
    all_gaps=keep_rows(matched,[original,secondary],1)
    for shift in [0,1,2]:
        perform(f'{label}_three_start_dates_{shift}',original,secondary,all_gaps,shift)
    perform(label+'_observed_intake',reported_only(original),secondary,base,0)
    perform(label+'_age_only_imputer',ageonly,secondary,base,0)
    perform(label+'_without_prior_growth',original,secondary,base,0,prior=False)
    perform('completion_'+label,completion,secondary,base,0,'completion')
    perform('completion_'+label+'_observed',reported_only(completion),secondary,base,0,'completion')
    perform('completion_'+label+'_survey_only_imputer',chart,secondary,base,0,'completion')
    perform('completion_'+label+'_gap',completion,secondary,base,2,'completion')
staff_support=keep_rows(base,[original,staff],0)
perform('roll_on_staff_sample',original,roll,staff_support,0)
perform('staff_imputed',original,staff_filled,base,0)
# Changes in the partial correlations when a full intervening year is introduced.
timing=[]
for test in ['roll','staff']:
    g1,adj=timing_scores[test+'_gap_same_anchors']
    g2,gap=timing_scores[test+'_gap']
    assert np.array_equal(g1,g2)
    for j,label in enumerate(['primary_first','secondary_first','directional_difference']):
        values=[];variances=[]
        for a,b in zip(adj,gap):
            def contrast(v):
                if j<2:return v[j]
                return (v[0][0]-v[1][0],v[0][1]-v[1][1])
            r,s=contrast(a);r2,s2=contrast(b)
            values.append(r-r2);variances.append((s-s2)@(s-s2))
        beta,se,df,_,_=pool(np.array(values),variances,len(g1))
        h=t.ppf(.975,df)*se
        timing.append(dict(test=test,direction=label,systems=len(g1),adjacent_minus_separated=beta,low=beta-h,high=beta+h))
pd.DataFrame(timing).to_csv(here/'gap_contrasts.csv',index=False,float_format='%.9g')
results=pd.DataFrame(estimates)
for names,family in [(['roll','staff'],'holm_two_asymmetries')]:
    ix=results[results.test.isin(names)&results.direction.eq('difference')].sort_values('p').index
    assert len(ix)==2
    results.loc[ix,family]=np.minimum(1,np.maximum.accumulate(results.loc[ix,'p']*[2,1]))
results.to_csv(here/'estimates.csv',index=False,float_format='%.10g')
support=pd.concat(ledgers,ignore_index=True)
support.to_csv(here/'support.csv.gz',index=False,compression={'method':'gzip','mtime':0})
membership=pd.crosstab(support.code,support.test)
membership.rename_axis(columns=None).to_csv(here/'country_support.csv')
ref=pd.read_csv(archive/'intake_mi.csv').query('gap_cap==10').iloc[0]
ours=results.query("test=='roll' and direction=='primary_first'").iloc[0]
assert np.allclose([ref.percent,ref.lo,ref.hi],[ours.effect,ours.low,ours.high],atol=2e-5)
assert ours.primary_imputed_windows==ref.imputed_windows
