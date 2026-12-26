"""Matched temporal order with country clustering and pooling over joint trajectories."""
from pathlib import Path
import sys
import numpy as np
import pandas as pd
from scipy.linalg import qr
from scipy.stats import t

here=Path(__file__).resolve().parent
old=here.parent/'direction-111'
archive=here.parent/'observed-audit'
sys.path.insert(0,str(archive))
from pooling import pool

source=pd.read_csv(here/'source.csv.gz')
codes=np.sort(source.code.unique());years=np.arange(source.year.min(),source.year.max()+1)
def wide(d,col):
    return d.pivot(index='code',columns='year',values=col).reindex(index=codes,columns=years).to_numpy()
def logpos(a):return np.log(np.where(a>0,a,np.nan))
def cutoff(flags,regs):
    span=np.full(flags.shape,999)
    for i in range(len(codes)):
        for r in np.unique(regs[i]):
            obs=np.flatnonzero(flags[i]&(regs[i]==r))
            span[i,obs]=0
            for a,b in zip(obs,obs[1:]):span[i,a+1:b]=b-a
    return span
class Pair:
    def __init__(self,arrays,flags,seg,ages):
        self.arrays=arrays;self.spans=[cutoff(f,seg) for f in flags];self.seg=seg;self.ages=ages
    def eligible(self,anchors,shift=0,cap=10,age=True,h=3):
        c,i=anchors
        ends=i[:,None]+np.array([-h,0,shift,h+shift])
        bounds=(ends[:,-1]<len(years))&(ends[:,0]>=0)
        c=c[bounds];i=i[bounds];ends=ends[bounds]
        ok=self.seg[c,ends[:,0]]==self.seg[c,ends[:,-1]]
        for a,s in zip(self.arrays,self.spans):
            ok &= np.isfinite(a[c[:,None],ends,0]).all(axis=1)&(s[c[:,None],ends]<=cap).all(axis=1)
        if age:ok &= np.isfinite(self.ages[c[:,None],ends]).all(axis=(1,2))
        c=c[ok];i=i[ok];keep=np.bincount(c,minlength=len(codes))[c]>=2
        return c[keep],i[keep]

def read_pair(label):
    with np.load(here/'draws'/(label+'.npz')) as f:
        a=f['log_counts'];ii=pd.Index(codes).get_indexer(f['codes']);flags=f['reported']
        arr=[];ff=[];seg=np.zeros((len(codes),len(years)),int)
        seg[ii]=f['segment']
        for j in range(2):
            z=np.full((len(codes),len(years),100),np.nan,dtype='float64')
            z[ii]=100*a[:,:,j].astype(float)
            mask=np.zeros(z.shape[:2],bool);mask[ii]=flags[:,:,j]
            arr.append(z);ff.append(mask)
    return Pair(arr,ff,seg,ages)

ages=np.stack([100*logpos(wide(source,s)) for s in ['upper_age','tertiary_age']],axis=-1)
pairs={l:read_pair(l) for l in ['stock','flow','direct_access','eu_all']}
for label in ['stock','flow']:
    a=pairs[label];staff=100*logpos(wide(source,'tertiary_staff'))
    pairs[label+'_staff']=Pair([a.arrays[0],staff[:,:,None]],[a.spans[0]==0,np.isfinite(staff)],a.seg,ages)
orig=pd.read_csv(old/'original_windows.csv')
low=pd.read_csv(old/'source.csv.gz')
pa=wide(low,'primary_age')
prior=np.load(archive/'draws/primary-gross-intake.npz')
first=np.full((*pa.shape,100),np.nan)
mask=np.zeros(pa.shape,bool)
for j,code in enumerate(prior['codes']):
    i=pd.Index(codes).get_indexer([code])[0]
    if i<0:continue
    first[i]=100*logpos(prior['values'][j].astype(float)*pa[i,:,None]/100)
    mask[i]=prior['reported'][j]
lr=100*logpos(wide(low,'lower_roll'))
pairs['prior_level']=Pair([first,lr[:,:,None]],[mask,np.isfinite(lr)],np.zeros(pa.shape,int),
                          np.stack([100*logpos(pa),100*logpos(wide(low,'lower_age'))],axis=-1))
grid=np.meshgrid(np.arange(len(codes)),np.arange(3,len(years)-3),indexing='ij')
allrows=tuple(x.ravel() for x in grid)
oldrows=(pd.Index(codes).get_indexer(orig.code),orig.anchor.to_numpy()-years[0])
assert np.min(oldrows[0])>=0
eligible111=np.isin(codes[allrows[0]],orig.code.unique())
roster=tuple(x[eligible111] for x in allrows)
result=[];ledger=[]
def fit(label,test,anchors,shift=0,cap=10,age=True,prior_growth=True,h=3):
    pair=pairs[label];c,i=pair.eligible(anchors,shift,cap,age,h)
    group,glist=pd.factorize(c,sort=True);g=len(glist);n=len(c)
    row=dict(pair=label,test=test,shift=shift,horizon=h,systems=g,windows=n,gap_cap=cap,age_controls=age,prior_growth=prior_growth)
    ends=i[:,None]+np.array([-h,0,shift,h+shift])
    d=pd.DataFrame(dict(code=codes[c],anchor=years[i]))
    for j,name in enumerate(['lower','higher']):
        d[name+'_filled']=(pair.spans[j][c[:,None],ends]>0).any(axis=1)
        row[name+'_filled']=int(d[name+'_filled'].sum())
    row['any_filled']=int((d.lower_filled|d.higher_filled).sum())
    ledger.append(d.assign(pair=label,test=test))
    row.update(first=d.anchor.min(),last=d.anchor.max())
    if g<4 or n<=g+4:
        result.append(dict(row,direction='insufficient support'));return
    X=pd.get_dummies(d.astype(str),columns=['code','anchor'],drop_first=True,dtype=float)
    fixed=[np.ones(n),X.drop(columns=['lower_filled','higher_filled'])]
    if age:
        ag=pair.ages[c[:,None],ends]
        fixed.extend([ag[:,1]-ag[:,0],ag[:,3]-ag[:,2]])
    Q,R,_=qr(np.column_stack(fixed),mode='economic',pivoting=True)
    rank=sum(abs(R.diagonal())>1e-8);Q=Q[:,:rank]
    if n<=rank+5:
        result.append(dict(row,direction='insufficient residual degrees of freedom'));return
    levels=[]
    for a in pair.arrays:
        v=a[c[:,None],ends,:]
        levels.append([s-Q@(Q.T@s) for s in [v[:,0],v[:,1]-v[:,0],v[:,3]-v[:,2]]])
    runs=[[],[],[]]
    for m in range(100):
        contrasts=[]
        for j in range(2):
            early,pred,_=[s[:,m%s.shape[1]] for s in levels[j]]
            other,prev,y=[s[:,m%s.shape[1]] for s in levels[1-j]]
            z=np.column_stack([early,other,prev] if prior_growth else [early,other])
            xy=np.column_stack([pred,y]);b,_,k,_=np.linalg.lstsq(z,xy,rcond=None)
            x,y=(xy-z@b).T
            mult=np.sqrt(g/(g-1)*(n-1)/(n-rank-k-1))
            slope=(x@y)/(x@x);u=x/np.linalg.norm(x);v=y/np.linalg.norm(y);r=u@v
            score=mult*np.bincount(group,weights=u*v-r*(u*u+v*v)/2)
            sb=mult*np.bincount(group,weights=x*(y-slope*x)/(x@x))
            runs[j].append([slope,sb@sb,np.arctanh(r),(score@score)/(1-r*r)**2])
            contrasts.append((r,score))
        diff=contrasts[0][0]-contrasts[1][0];s=contrasts[0][1]-contrasts[1][1]
        runs[2].append([diff,s@s])
    def interval(x,v):
        b,se,df,frac,mc=pool(x,v,g);half=t.ppf(.975,df)*se
        return np.array([b,b-half,b+half]),2*t.sf(abs(b/se),df),frac,mc
    for j,label2 in enumerate(['lower_first','higher_first','difference']):
        a=np.asarray(runs[j]);b,p,frac,mc=interval(a[:,0],a[:,1])
        rec=dict(row,residual_df=n-rank-k-1,direction=label2,p=p,missing_variance=frac,mc_se=mc)
        if j<2:
            rec.update(zip(['percent','low','high'],100*np.expm1(np.log(1.1)*b)))
            rec['slope']=b[0];r=np.tanh(interval(a[:,2],a[:,3])[0])
        else:r=b
        rec.update(zip(['r','r_low','r_high'],r));result.append(rec)

for label in ['stock','flow']:
    a=pairs[label]
    for test,rows in [('all',allrows),('original_111',roster),('original_anchors',oldrows)]:
        fit(label,test,rows)
    for cap in [0,5]:fit(label,f'gap_cap_{cap}',allrows,cap=cap)
    fit(label,'without_age_controls',allrows,age=False)
    fit(label,'without_prior_growth',allrows,prior_growth=False)
    common=allrows
    for shift in [0,1,2]:common=a.eligible(common,shift)
    for shift in [0,1,2]:fit(label,f'start_plus_{shift}',common,shift)
    overlap=a.eligible(oldrows)
    fit('prior_level','primary_on_'+label+'_anchors',overlap)
    fit(label+'_staff','reported_teachers',allrows)

both=pairs['stock'].eligible(pairs['flow'].eligible(allrows))
for label in ['stock','flow']:fit(label,'shared_flow_stock',both)
both=pairs['eu_all'].eligible(pairs['direct_access'].eligible(allrows))
for label in ['eu_all','direct_access']:fit(label,'shared_qualified',both)
fit('direct_access','all',allrows)
# Post-design denominator check: school and administrative measures are held fixed.
official=np.stack([100*logpos(wide(source,s+'_official')) for s in ['upper_age','tertiary_age']],axis=-1)
for label in ['flow','stock','direct_access','eu_all','stock_staff','flow_staff']:
    a=pairs[label]
    b=Pair.__new__(Pair)
    b.arrays,b.spans,b.seg,b.ages=a.arrays,a.spans,a.seg,official
    pairs[label+'_official']=b
for base in ['flow','stock']:
    label=base+'_official';a=pairs[label]
    for test,rows in [('all',allrows),('original_111',roster),('original_anchors',oldrows)]:
        fit(label,test,rows)
    fit(label,'gap_cap_0',allrows,cap=0)
    fit(label,'without_prior_growth',allrows,prior_growth=False)
    common=a.eligible(a.eligible(a.eligible(allrows),1),2)
    for shift in [0,1,2]:fit(label,f'start_plus_{shift}',common,shift)
    overlap=a.eligible(oldrows)
    fit('prior_level','primary_on_'+label+'_anchors',overlap)
    fit(base+'_staff_official','reported_teachers',allrows)
both=pairs['stock_official'].eligible(pairs['flow_official'].eligible(allrows))
for label in ['stock_official','flow_official']:fit(label,'shared_flow_stock',both)
both=pairs['eu_all_official'].eligible(pairs['direct_access_official'].eligible(allrows))
for label in ['eu_all_official','direct_access_official']:fit(label,'shared_qualified',both)
# Small-cluster influence in the strict graduate test.
small=pairs['flow'].eligible(allrows)
for c in np.unique(small[0]):
    keep=small[0]!=c
    fit('flow','omit_'+codes[c],tuple(v[keep] for v in small))
# Locate the loss of the enrolment result by geography and calendar coverage.
matched=pairs['stock_official'].eligible(pairs['flow_official'].eligible(allrows))
for key,mask in [('flow_countries_all_years',np.isin(allrows[0],np.unique(matched[0]))),
                 ('flow_years_all_countries',np.isin(allrows[1],np.unique(matched[1])))]:
    fit('stock_official',key,tuple(v[mask] for v in allrows))
one_year=np.meshgrid(np.arange(len(codes)),np.arange(1,len(years)-1),indexing='ij')
annual=tuple(x.ravel() for x in one_year)
for label in ['stock_official','flow_official']:
    fit(label,'one_year_changes',annual,h=1)
over=pairs['stock_official'].eligible(pairs['flow_official'].eligible(annual,h=1),h=1)
for label in ['stock_official','flow_official']:fit(label,'one_year_shared',over,h=1)
results=pd.DataFrame(result)
s=results[(results.test=='all') & results.pair.isin(['stock','flow']) & (results.direction=='difference')].sort_values('p')
assert len(s)==2
results.loc[s.index,'holm_two']=np.minimum(1,np.maximum.accumulate(s.p.to_numpy()*[2,1]))
ss=results[(results.test=='all')&results.pair.isin(['stock_official','flow_official'])&(results.direction=='difference')].sort_values('p')
results.loc[ss.index,'holm_two_official_sensitivity']=np.minimum(1,np.maximum.accumulate(ss.p.to_numpy()*[2,1]))
results.to_csv(here/'estimates.csv',index=False,float_format='%.10g')
led=pd.concat(ledger,ignore_index=True)
led.to_csv(here/'windows.csv.gz',index=False,compression={'method':'gzip','mtime':0})
pd.crosstab(led.code,[led.pair,led.test]).to_csv(here/'country_support.csv')
