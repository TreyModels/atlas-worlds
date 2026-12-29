import numpy as np
import pandas as pd
from scipy.stats import t

def support(d):
    return d[d.groupby('code').code.transform('size')>=2]

def fit(d,controls):
    g,n=d.code.nunique(),len(d)
    out=dict(systems=g,n=n)
    if g<30 or n<80: return out,None
    flags=pd.get_dummies(d[['code','year']].astype(str),drop_first=True,dtype=float)
    z=np.column_stack([np.ones(n),d[controls],flags])
    xy=d[['x','y']].to_numpy()
    b,_,rank,_=np.linalg.lstsq(z,xy,rcond=None)
    if n<=rank+1: return out,None
    x,y=(xy-z@b).T
    xx,yy,xy=x@x,y@y,x@y
    if min(xx,yy)<1e-14: return out,None
    x,y=x/np.sqrt(xx),y/np.sqrt(yy)
    r=x@y
    ic=pd.Series(x*y-r*(x*x+y*y)/2,index=d.code).groupby(level=0).sum()
    ic*=np.sqrt(g/(g-1)*(n-1)/(n-rank-1))
    se=np.linalg.norm(ic)
    h=t.ppf(.975,g-1)*se
    out.update(r=r,se=se,lo=r-h,hi=r+h,p=2*t.sf(abs(r/se),g-1),slope=xy/xx,xx=xx,yy=yy,xy=xy)
    return out,ic

def holm(p):
    v=p.fillna(1).sort_values()
    return (v*np.arange(len(v),0,-1)).cummax().clip(upper=1)

# fit() above follows the MASSMECH diagnostics-dec29 partial correlation and cluster score.
import matplotlib.pyplot as plt
plt.rcParams['pdf.fonttype']=42
w=pd.read_csv('windows.csv.gz')
splits=pd.read_csv('splits.csv')
ref=splits.query("series=='tax_CR.MOD.2_es' & moderator=='income'").iloc[0]
assert len(splits)==136 and np.allclose(holm(splits.p_diff).sort_index(),splits.holm_diff)
f=support(w[w.key=='tax_CR.MOD.2'].sort_values('year')).copy()
p=pd.read_csv('annual.csv.gz').merge(pd.read_csv('staff.csv.gz'),how='outer',on=['code','year'],validate='1:1')
p['density']=p.lower_staff/p.lower_age
p['rev']=np.log((p.tax_share*p.income/100).where(p.tax_share*p.income>0))
p['spend']=np.log(p['all'].where(p['all']>0))
for h,s in [(-5,'a'),(0,'b'),(5,'c'),(10,'d')]:
    k=p[['code','year','density','spend','rev','lower_age','income']].copy()
    k.year-=h
    f=f.merge(k.rename(columns={c:c+s for c in k.columns[2:]}),on=['code','year'],how='left',validate='m:1')
cut=f.income.median()
assert abs(cut-ref.cut)<1e-8
f=f.dropna(subset=['income']).copy()
f['high']=f.income>=cut
f=f[f.groupby(['high','code']).year.transform('size')>=2].copy()
f['x']=f.e1-f.e0
f['y']=f.s2-f.s1
f['prior']=f.s1-f.s0
print(f.groupby('high')[['s0','s1','y']].median(),np.exp(cut))
print('increasing tax share and falling receipts',len(f.query('x>0 & revb<reva')),len(f.query('x>0').dropna(subset=['reva','revb'])))
rows=[]
def calc(name,data,controls=['s0','e0','prior']):
    rec={'model':name}
    both=[]
    for flag,label in [(False,'low'),(True,'high')]:
        d=support(data[data.high==flag].dropna(subset=['x','y']+controls))
        res,score=fit(d,controls)
        for k in ('systems','n','r','lo','hi','slope'):rec[label+'_'+k]=res.get(k,np.nan)
        rec[label+'_mean']=d.s0.mean()
        both.append(score)
    if all(a is not None for a in both):
        rec['diff']=rec['high_r']-rec['low_r']
        se=np.linalg.norm(both[1].sub(both[0],fill_value=0))
        h=t.ppf(.975,min(map(len,both))-1)*se
        rec.update(lo=rec['diff']-h,hi=rec['diff']+h)
    rows.append(rec)
calc('Tax share',f)
assert abs(rows[0]['diff']-ref.delta)<1e-7
calc('Completion first',f.assign(x=f.s1-f.s0,y=f.e2-f.e1,prior=f.e1-f.e0))
# Common support within the same anchor. Iteratively drop rows without a peer in
# the other arm and countries that provide fewer than two rows in either arm.
def common(d,size=False):
    d=d.copy()
    while True:
        kept=[]
        for year,q in d.groupby('year'):
            a=q[~q.high]; b=q[q.high]
            ok=abs(a.s0.to_numpy()[:,None]-b.s0.to_numpy())<=5
            if size:
                ratio=a.lower_agea.to_numpy()[:,None]/b.lower_agea.to_numpy()
                ok &= (ratio>=.5)&(ratio<=2)
            kept.extend(a.index[ok.any(1)]); kept.extend(b.index[ok.any(0)])
        x=d.loc[kept]
        x=x[x.groupby(['code','high']).year.transform('size')>=2]
        if len(d)==len(x):return x
        d=x
calc('Completion overlap',common(f))
calc('Plus cohort size',common(f,True))
r=f.dropna(subset=['reva','revb'])
calc('Tax share, same rows',r)
calc('Receipts per resident',r.assign(x=r.revb-r.reva,e0=r.reva))
calc('Receipts with overlap',common(r).assign(x=r.revb-r.reva,e0=r.reva))
for k in ['density','spend']:
    calc(k,f.assign(y=f[k+'c']-f[k+'b'],prior=f[k+'b']-f[k+'a'],initial=f[k+'a']),['initial','e0','prior','s0'])
d=pd.DataFrame(rows)
d.to_csv('results.csv',index=False)
print(d.round(3).to_string(index=False))
q=d[d.model.isin(['Tax share','Completion overlap','Receipts with overlap','Receipts per resident'])].dropna(subset=['diff'])
fig,ax=plt.subplots(figsize=(7.1,2.95),layout='constrained')
for j,(lab,title,color,m) in enumerate([('low','Below median income','#12665E','o'),('high','At or above median','#B34E30','s')]):
    v=q[lab+'_r']
    ax.errorbar(v,np.arange(len(q))+(j-.5)*.27,xerr=[v-q[lab+'_lo'],q[lab+'_hi']-v],fmt=m,ms=6,lw=1.6,capsize=2,color=color,label=title)
ax.set_yticks(range(len(q)),q.model,fontsize=10)
ax.invert_yaxis()
ax.axvline(0,lw=1,color='#738798',zorder=0)
ax.spines[['top','right','left']].set_visible(False)
ax.tick_params(axis='y',length=0)
ax.legend(loc='lower center',bbox_to_anchor=(.5,1),ncol=2,frameon=False,fontsize=9)
ax.set_xlabel('Partial correlation with later completion gains')
fig.savefig('figures/fiscal.pdf',metadata={'CreationDate':None})
