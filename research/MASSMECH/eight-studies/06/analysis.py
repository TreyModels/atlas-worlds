"""Country-level simulation, recovering the reported pooled comparison and varying its target."""
import numpy as np, pandas as pd
import replay as r
from scipy.stats import binomtest
import matplotlib as mpl
mpl.use("Agg")
import matplotlib.pyplot as plt
ids=np.arange(r.C)
ref=pd.read_csv('data/paired.csv').query('run=="additional"')
a=np.stack([r.fit(r.setup(tr),ids)[1:].reshape(-1,r.R) for tr in [False,True]])
out=[]
def emit(s,label,b):
    k=int(b.sum())
    lo,hi=binomtest(k,len(b)).proportion_ci()
    out.append([s,label,k,len(b),100*b.mean(),100*lo,100*hi])
    row=ref.query('scenario==@s & metric==@label')
    assert abs(row['mean'].iloc[0]-b.mean())<1e-8
for j,s in enumerate(r.scenarios):
    for q,label in enumerate(['base','trend']):
        emit(s,label,np.abs(a[q,j])>1 if j==0 or j>=5 else a[q,j]>1)
    if j>=4: emit(s,'matched',r.fit(r.setup(oracle=j),ids)[1:].reshape(-1,r.R)[j]>1)
pooled=pd.DataFrame(out,columns=['scenario','model','k','n','pct','lo','hi'])
pooled.to_csv('replication.csv',index=False)
print(pooled.round(3).to_string(index=False))
def residual(x,z):return x-z@np.linalg.lstsq(z,x,rcond=None)[0]
for tr in [False,True]:
    use=r.N[r.ix]>=(4 if tr else 1)
    controls=np.column_stack([r.project(v,tr) for v in r.Z[:,1:].T])[use]
    x=r.project(r.v,tr)[use]
    rem=residual(x,controls)
    signals=np.column_stack([r.project(v,tr) for v in r.sigs.T])[use]
    slopes=10*rem@signals/(rem@x)
    print('trends',tr, 'G',sum(r.N>=(4 if tr else 1)),'n',use.sum(),'exact pooled %',np.round(100*np.expm1(slopes),5))
    if not tr:
        w=pd.Series(rem*x/(rem@x)).groupby(r.d.region).sum()
        print('regional weights',w)
        print('income + weight',sum(rem*x*(r.low==1))/(rem@x))
        print('lag missing',r.d.lag.isna().sum())
# Independent diagnostic. Strip known nuisance terms. Aggregate by within-system enrolment dispersion.
vx=r.v/10
ss=np.bincount(r.ix,vx**2,minlength=r.C)
keep=ss>1e-10
noise=np.bincount(r.ix,vx*r.eps,minlength=r.C)[keep]/ss[keep]
w=ss[keep]
w/=sum(w)
country=r.d.groupby('country')[['code','region']].first().loc[ids[keep]]
reg=country.region.map({'Asia':1.,'Africa':-1.}).fillna(0.).to_numpy()
regions,ii=np.unique(country.region,return_inverse=True)
rng=np.random.default_rng(60629)
split=np.zeros(len(w),bool)
for i in range(len(regions)):
    ix=rng.permutation(np.flatnonzero(ii==i))
    split[ix[:len(ix)//2]]=True
random_sign=rng.choice([-1.,1.],len(w))
country.assign(training=split,random_sign=random_sign,weight=w).to_csv('split.csv')
print(country.groupby(['region',split]).size())
print('nonzero systems',len(w),'training',sum(split),'evaluation',sum(~split))
# Enumerate all 15 nonempty partitions apart from label exchange.
masks=np.array([[int(c) for c in f'{i:05b}'] for i in range(1,16)])[:,ii]
def wm(X):return X/X.sum(axis=-1,keepdims=True)
A,B=wm(masks*w*split),wm((1-masks)*w*split)
p=(masks*w*split).sum(1)/sum(w*split)
train=wm(split*w)
test=wm((~split)*w)
qreg=wm(np.array([w*(reg==j) for j in [-1,1]]))
def tests(b):
    mu=w@b
    diff=np.abs((qreg[1]-qreg[0])@b)
    variance=w@((b-mu)**2)
    left=A@b
    right=B@b
    scores=(p*(1-p))[:,None]*(left-right)**2
    best=np.argmax(scores,axis=0)
    ind=np.arange(b.shape[1])
    pooled=train@b
    pred=np.where(masks[best].T>0,left[best,ind],right[best,ind])
    gain=test@((b-pooled)**2-(b-pred)**2)
    return np.stack([diff,variance,gain])
N=5000
null=tests(noise[:,None]*rng.standard_normal((len(w),N)))
threshold=np.quantile(null,.95,axis=1)
threshold[-1]=max(0.,threshold[-1])
err=noise[:,None]*rng.standard_normal((len(w),N))
print('critical values',threshold)
rows=[]
for shape,signal in [('uniform',np.ones(len(w))),('regional',reg),('random',random_sign)]:
    for dose in [0,1,2,5,10]:
        stats=tests(err+(signal*np.log1p(dose/100.))[:,None])
        assert np.isfinite(stats).all()
        for i,method in enumerate(['contrast','variance','prediction']):
            flag=stats[i]>threshold[i]
            k=int(flag.sum())
            lo,hi=binomtest(k,N).proportion_ci()
            rows.append([shape,dose,method,N,k,flag.mean()*100,lo*100,hi*100,stats[i].mean(),threshold[i]])
perf=pd.DataFrame(rows,columns=['shape','dose','method','N','n','pct','lo','hi','mean','critical'])
perf.to_csv('performance.csv',index=False)
print(perf.pivot(index=['shape','dose'],columns='method',values='pct'))
print(perf.query('method=="prediction"')[['shape','dose','mean']])
extra=tests(err+np.log(1.10)*rng.choice([-1.,1.],err.shape))
print('Fresh sign allocation, 10%',(extra>threshold[:,None]).mean(axis=1),extra[2].mean())
print('10% fixed random Asia less Africa log slope',np.log(1.10)*(qreg[1]-qreg[0])@random_sign)
ar=pd.read_csv('data/archive.csv')
pv=ar.query('trend==0 & ~(x=="sec" & y=="gdppc_log")').both_emp_p_up.values
assert len(pv)==271
print('Minimum adjusted p',np.min(np.sort(np.r_[1/401,pv])*272/np.arange(1,273)))
print('Grouping summary',pd.read_csv('data/grouping.csv').query('model=="same_group" & scenario=="10pct"'))
sp=pd.read_csv('data/splits.csv')
print('splits',len(sp),sp.p_diff.notna().sum(),sp.opposite.sum(),(sp.holm_cancel<=.05).sum())
print(sp.loc[sp.holm_diff<=.05,['series','moderator','holm_diff','low_r','high_r']])
cf=pd.read_csv('data/confusions.csv').query('arm!="outsider"')
print('four-way cases',cf.groupby('coverage').cases.sum(),cf[cf.arm==cf.prediction].groupby('coverage').cases.sum())
navy,teal,rust='#162E42','#12665E','#B34E30'
mpl.rcParams.update({'font.size':9,'pdf.fonttype':42,'axes.spines.top':False,'axes.spines.right':False,'axes.spines.left':False,'axes.edgecolor':'#97a8b3','text.color':navy,'xtick.color':navy,'ytick.color':navy,'axes.labelcolor':navy,'axes.axisbelow':True})
def save(fig,name):
    fig.savefig('figures/'+name+'.pdf')
    plt.close(fig)
fig,ax=plt.subplots(figsize=(6.18,3.84))
fig.subplots_adjust(left=.28,right=.884,bottom=.16,top=.82)
ax.grid(axis='x',color='#d9e3e6')
ax.set_yticks(np.arange(7),['Zero','Uniform 2%','Uniform 5%','Uniform 10%','Earlier exposure','Opposite by region','Opposite by income'])
ax.set_xlim(-2,102)
ax.set_ylim(6.5,-.6)
ax.set_xlabel('Repetitions meeting the criterion (%)')
ax.tick_params(axis='y',length=0)
for i,(model,label,color,mark) in enumerate([('base','Country and decade',teal,'o'),('trend','Plus country trends',rust,'^')]):
    v=pooled.query('model==@model')
    y=np.arange(7)+(.157 if i else -.157)
    ax.errorbar(v.pct,y,xerr=[v.pct-v.lo,v.hi-v.pct],fmt=mark,color=color,label=label,ms=4,capsize=2)
    for pos,x in zip(y,v.pct):ax.text(103,pos,f'{x:.2f}',ha='left',va='center',color=color,fontsize=8.0)
ax.set_xticks(range(0,101,20))
ax.legend(ncol=2,loc='lower center',bbox_to_anchor=(.39,1.03),frameon=False,handletextpad=.4,columnspacing=1.5)
save(fig,'signs')
fig,ax=plt.subplots(figsize=(6.18,3.32))
fig.subplots_adjust(left=.105,right=.965,bottom=.165,top=.84)
ax.grid(axis='y',color='#d9e3e6')
ax.set_ylabel('Repetitions above cutoff (%)')
ax.set_xlabel('Assigned magnitude per ten enrolment points (%)')
for i,(method,label,color,mark,style) in enumerate([('contrast','Known contrast',teal,'o','-'),('variance','Slope variance',rust,'^','--'),('prediction','Learned groups',navy,'s','-.')]):
    v=perf.query('method==@method & shape=="regional"')
    ax.errorbar(v.dose,v.pct,yerr=[v.pct-v.lo,v.hi-v.pct],fmt=mark,linestyle=style,color=color,label=label,ms=4,capsize=2)
ax.set_xticks([0,1,2,5,10])
ax.set_ylim(-2,104)
ax.legend(ncol=3,loc='lower center',bbox_to_anchor=(.5,1),frameon=False,columnspacing=1.1,handletextpad=.35,fontsize=8.35)
save(fig,'targets')
# Same direction and trend-free model on the 191-system trend sample.
common=np.where(r.N>=4)[0]
initial=r.fit(r.setup(False),common)[1:].reshape(-1,r.R)
print('common sample base',[(s,int(((abs(initial[i]) if i==0 or i>=5 else initial[i])>1).sum())) for i,s in enumerate(r.scenarios)])
for j in [1,4]:
    shift=(initial[j]>1).astype(int)-(a[1,j]>1).astype(int)
    print('common base less trend, paired interval', np.mean(shift)+np.array([-1,1])*1.96*np.std(shift,ddof=1)/np.sqrt(r.R))
print('corrected BH counts',ar.groupby('trend').q_BH_separate_FE.apply(lambda x:(x<=.05).sum()).to_dict(),int((ar.both_q_BH272<=.05).sum()))
