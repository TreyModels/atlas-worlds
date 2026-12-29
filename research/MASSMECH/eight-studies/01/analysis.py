"""Run from this directory. All inputs are country or stage summaries."""
import matplotlib; matplotlib.use("Agg")
import pandas as pd, numpy as np, matplotlib.pyplot as plt
from pathlib import Path
read=lambda key: pd.read_csv(Path("inputs")/(key+".csv"))
navy,teal,rust="#162E42","#12665E","#B34E30"
plt.rcParams.update({"font.size":9.3,"axes.spines.top":False,"axes.spines.right":False,"axes.edgecolor":"#9DAAB2","axes.labelcolor":navy,"text.color":navy,"pdf.fonttype":42})
def save(name):
    plt.tight_layout(pad=.5)
    plt.savefig("figures/"+name+".pdf")
    plt.close()
d=read('changes')
assert len(d)==99
for name,x in d.groupby('stage'):
    x=x.dropna(subset=['d'])
    print(name,len(x),sum(x.d<0),sum((x.d<0)&(x.absolute_pp>0)),np.exp(x.d.median()))
    assert np.allclose(x.d,np.log(x.top1/(100-x.top1)*((100-x.bottom1)/x.bottom1)/(x.top0/(100-x.top0)*((100-x.bottom0)/x.bottom0))))
x=d.query("stage=='secondary' and interior").copy()
print(x[['iso3','bottom0','absolute_pp','factor']].sort_values('bottom0').round(2))
print(read('bootstrap').query("metric=='factor'"))
fig,ax=plt.subplots(figsize=(6.16,3.32))
for low,c,m,label in [(True,teal,'o','Below 5%'),(False,rust,'^','At least 5%')]:
    b=x.loc[(x.bottom0<5)==low]
    ax.scatter(b.absolute_pp,b.d,color=c,marker=m,label=label+" (n = %d)"%len(b),s=32,zorder=4,edgecolors='white',linewidth=.5)
for line in [ax.axhline(0),ax.axvline(0)]: line.set(color='#8C989A',lw=.8)
ax.set(xlabel='Change in richer minus poorer completion (percentage points)',ylabel='Final odds ratio / initial odds ratio')
ticks=np.array([.1,.25,.5,1,2,4,8])
ticks=ticks[(np.log(ticks)>x.d.min()-.15)&(np.log(ticks)<x.d.max()+.15)]
ax.set_yticks(np.log(ticks),labels=['%g'%i for i in ticks])
ax.legend(ncol=2,loc='lower left',bbox_to_anchor=(0,1),title='Initial completion in poorer households',frameon=False)
save('odds')
p=read('predictions')
print(p.groupby(['model','stage']).hit.sum().unstack())
h=p.pivot(index=['iso3','stage'],columns='model',values='hit')
diff=(h.fixed-h.majority).groupby(level=0).sum()
boot=np.random.default_rng(148).choice(diff.to_numpy(),(20000,33)).sum(axis=1)*100/99
print('paired resample',np.percentile(boot,[2.5,97.5]),h.groupby(['fixed','majority']).size())
t=read('cases').query("route=='conditional' and arm=='main'").copy()
assert len(t)==23
print(t.groupby(t.K>0).agg(n=('rich','size'),advanced=('rich_obs',lambda a:sum(a>0)),above=('rich',lambda a:sum(a>0))))
fig,axes=plt.subplots(1,2,figsize=(6.16,2.63),sharey=True)
for ax,key,title,col in zip(axes,['rich','poor'],['Richer households','Poorer households'],[navy,teal]):
    u,v=t.x*10,t[key]
    m,b=np.polyfit(u,v,1)
    print(key,m*10,b)
    ax.axhline(0,color='#AAB4B8',lw=.8)
    ax.scatter(u,v,c=col,s=25,edgecolors='white',linewidth=.45)
    ax.plot([0,u.max()],[b,b+u.max()*m],c=col,lw=1)
    ax.set_title(title,fontsize=10)
    ax.set_xticks([0,5,10,15,20,25])
axes[0].set_ylabel('Later excess (points/decade)')
fig.supxlabel('Earlier primary catch-up by poorer group (points per decade)',fontsize=9.3)
save('timing')
