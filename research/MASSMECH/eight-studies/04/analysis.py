"""National aggregates only. Run in this directory."""
import numpy as np, pandas as pd
from scipy.optimize import linear_sum_assignment
from scipy.stats import t
import matplotlib as mpl
mpl.use("Agg")
import matplotlib.pyplot as plt
from pathlib import Path
D=Path('data')
def get(name):
    return pd.read_csv(D/(name+'.csv'))
en=get('enrolment')
A=get('annual').set_index(['code','year'])
B=get('births').set_index(['code','year']).Births.unstack()
p=en.query("stage=='primary' and f1<f0").set_index('code').sort_index()
p['decline']=p.f0-p.f1
p['growth']=100*(p.p1/p.p0-1)
p['share']=100*(p.p1/p.p0*p.pop0/p.pop1-1)
p['enrolled']=100*(p.n1/p.n0-1)
p['births']=100*(B[2019]/B[2000]-1)
p['rise']=p.growth>0
print('Systems by stage and mean gross ratio contributions')
print(en.groupby('stage').agg(n=('code','size'),gain=('gain','mean'),pupils=('numerator','mean'),age=('denominator','mean')))
print('TFR declines, counts growing, share falling within growing, more births, missing')
print(len(p),p.rise.sum(),(p.rise&(p.share<0)).sum(),(p.births>0).sum(),p.births.isna().sum())
print(pd.crosstab(p.rise,p.births>0))
print(pd.crosstab(p.region,p.rise))
d=get('budget').set_index('code')
p['outlay']=100*(d.budget1/d.budget0*p.pop1/p.pop0-1)
p['cost']=100*((1+p.outlay/100)/(1+p.growth/100)-1)
for key,name in [('20162','staff'),('CR.MOD.1','finish')]:
    a=A[key].unstack()
    p[name]=a[2019]-a[2000] if name=='finish' else 100*(a[2019]/a[2000]-1)
p['density']=100*((1+p.staff/100)/(1+p.growth/100)-1)
print(p.groupby('rise')[['enrolled','decline','outlay','cost','staff','density','finish']].agg(['count','median']).T)
def match(data,lim,base=100):
    g=data[data.rise]
    s=data[~data.rise]
    diff=np.abs(g.decline.values[:,None]-s.decline.values)
    i,j=linear_sum_assignment(np.where((diff<=lim)&(np.abs(g.f0.values[:,None]-s.f0.values)<=base),diff,1e5))
    keep=(diff[i,j]<=lim)&(np.abs(g.f0.values[i]-s.f0.values[j])<=base)
    return g.iloc[i[keep]],s.iloc[j[keep]]
cols=['decline','f0','births','growth','share','enrolled','staff','density','finish','outlay','cost']
g,s=match(p,.1)
print("Matched",len(g))
print('Largest gap',np.max(abs(g.decline.values-s.decline.values)))
rows=[]
rng=np.random.default_rng(6219)
for key in cols:
    z=pd.DataFrame({'rise':g[key].values,'fall':s[key].values}).dropna()
    dif=(z['fall']-z.rise).to_numpy()
    lo,hi=np.quantile(rng.choice(dif,size=(10000,len(z))).mean(axis=1),[.025,.975])
    rows.append([key,len(z),*z.mean(),dif.mean(),lo,hi])
print(pd.DataFrame(rows,columns=['item','pairs','rise','fall','diff','lo','hi']).round(3))
pd.DataFrame({'growing':g.index,'shrinking':s.index,'difference':g.decline.values-s.decline.values}).to_csv('pairs.csv',index=False)
print("Additional sensitivity")
for limit in [.05,.2,.1]:
    a,b=match(p,limit,.5 if limit==.1 else 100)
    print(limit,len(a),(b[cols].reset_index(drop=True)-a[cols].reset_index(drop=True)).mean().round(2))
print(pd.concat([g[cols].reset_index(),s[cols].reset_index()],axis=1).round(2).to_string(index=False))
dates=[]
for k,(entry,duration) in enumerate([('299905','299932'),('999975','999976'),('999977','999978')],1):
    for c in p.index:
        if c not in B.index: continue
        a=A.loc[c].reindex(range(2000,2020))[[entry,duration,'SAP.'+str(k)]]
        if a.isna().any().any() or a.iloc[:,:2].nunique().max()!=1:continue
        age,years=a.iloc[0,:2].astype(int)
        births=np.convolve(B.loc[c].to_numpy(),np.ones(years))[a.index.to_numpy()-age-1975]
        sap=a.iloc[:,-1].to_numpy()
        assert np.isfinite(births).all() and np.all(sap>0)
        for cutoff in [.95,1.]:
            def first(z):
                hits=np.where((z[1:-1]<cutoff*z[0])&(z[2:]<cutoff*z[0]))[0]
                return hits[0]+2001 if hits.size else 2020
            dates.append([c,k,cutoff,first(births),first(sap)])
dates=pd.DataFrame(dates,columns=['code','stage','cut','born','resident'])
dates.to_csv('dates.csv',index=False)
for key,x in dates.groupby(['stage','cut']):
    hit=x.born<2020
    seen=x.resident<2020
    print(key,len(x),hit.sum(),seen.sum(),(hit&seen).sum(),(hit&seen&((x.born-x.resident).abs()<=2)).sum(),x.loc[seen,'resident'].median())
z=dates.query('cut==.95').pivot(index='code',columns='stage',values='resident').dropna()
print('common',len(z),(z<2020).sum(),len(z[z.max(axis=1)<2020]))
print(z[z.max(axis=1)<2020].head(20))
co=get('cohorts').dropna()
co.primary/=10
def fit(x,y,extra):
    X=np.column_stack((np.ones(len(co)),pd.get_dummies(co.region,drop_first=True,dtype=float),co[['base_income','primary0','f0',*extra,x]]))
    P=np.linalg.pinv(X)
    b=P@co[y].to_numpy()
    e=co[y].to_numpy()-X@b
    half=t.ppf(.975,len(co)-np.linalg.matrix_rank(X))*np.linalg.norm(P[-1]*e/(1-(X*P.T).sum(axis=1)))
    print(x,y,len(co),b[-1],b[-1]-half,b[-1]+half)
fit('primary','fewer',[])
fit('fewer','lower',['primary','lower0'])
pos=(co[['primary','fewer','lower']]>0)
print(pos.all(axis=1).sum(),(pos.groupby(co.region).mean().prod(axis=1)*co.groupby('region').size()).sum())
navy,teal,rust='#162E42','#12665E','#B34E30'
mpl.rcParams.update({'font.size':9,'pdf.fonttype':42,'axes.spines.top':False,'axes.spines.right':False,'axes.spines.left':False,'axes.edgecolor':'#97a8b3','text.color':navy,'xtick.color':navy,'ytick.color':navy,'axes.labelcolor':navy,'axes.axisbelow':True})
def save(fig,name):
    fig.savefig('figures/'+name+'.pdf')
    plt.close(fig)
assert len(g)==34 and len(co)==111
fig,ax=plt.subplots(figsize=(6.18,3.6))
fig.subplots_adjust(left=.12,bottom=.16,right=.97,top=.8)
ax.grid(axis='y',color='#d9e3e6')
ax.axhline(0,color=navy,lw=.9)
for ok,color,mark,label in [(True,teal,'o','More children (57)'),(False,rust,'^','Fewer children (40)')]:
    q=p[p.rise==ok]
    ax.scatter(q.decline,q.growth,color=color,marker=mark,s=24,alpha=.85,edgecolor='white',linewidth=.4,label=label)
for c,name,dy in [('JAM','Jamaica',-9),('BHR','Bahrain',6)]:
    ax.annotate(name,(p.loc[c,'decline'],p.loc[c,'growth']),xytext=(4,dy),textcoords='offset points',fontsize=8)
ax.set_xlabel('Decline in total fertility (births per woman)')
ax.set_ylim(min(-46,p.growth.min()-4),p.growth.max()+8)
ax.legend(loc='lower left',ncol=2,bbox_to_anchor=(-.04,1),frameon=False,handletextpad=.3)
fig.text(.045,.935,'Change in primary-age population, 2000–2019 (%)',weight='bold',fontsize=10)
save(fig,'fertility')
fig,ax=plt.subplots(figsize=(6.18,3.28))
fig.subplots_adjust(left=.225,bottom=.155,right=.965,top=.82)
ax.grid(axis='y',color='#d9e3e6')
for stage,mark,color,name in [(1,'o',teal,'Primary'),(2,'^',rust,'Lower secondary'),(3,'s',navy,'Upper secondary')]:
    w=dates.query('stage==@stage & cut==.95')
    u=np.arange(2000,2019)
    v=np.array([(w.resident<=y).sum() for y in u])/len(w)*100
    ax.plot(u,v,marker=mark,ms=4,color=color,label=name+' ('+str(len(w))+')',lw=1.45)
ax.set_ylabel('Systems crossing threshold (%)')
ax.set_xticks(u[::3])
ax.set_xlim(1999.75,2018.3)
ax.set_ylim(0,50)
ax.legend(loc='lower center',bbox_to_anchor=(.43,1.025),ncol=3,frameon=False,columnspacing=1.05,fontsize=8.2,handlelength=1.5)
ax.set_xlabel('First year of a two-year decline relative to 2000')
fig.subplots_adjust(left=.11,bottom=.16,right=.955)
ax.legend(loc='lower center',bbox_to_anchor=(.47,1.03),ncol=3,frameon=False,columnspacing=1.05,fontsize=8.2,handlelength=1.5)
save(fig,'agebands')
