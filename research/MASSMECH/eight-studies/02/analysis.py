"""Run from 02 with pandas, numpy and matplotlib. Amounts are per resident unless stated."""
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
plt.rcParams['pdf.fonttype']=42
d=pd.read_csv('oecd_panel.csv').merge(pd.read_csv('oecd_quality_broad.csv'),validate='1:1').query('allfunds_three').copy()
assert len(d)==219 and d.code.nunique()==16 and (d.end-d.start==3).all()
d['required']=-100*d.dg/d.h0
d['full']=(d.dg<0)&(d.dh>=-d.dg)
assert (d.full==d.status.eq('full')).all()
u=pd.read_csv('uis_panel.csv').query('pair')
u=d.merge(u,on=['stage','code','start','end'],suffixes=['','_uis'])
print(u.groupby(['stage','status','status_uis']).size())
print(u.query('full')[['code','stage','start','dg_uis','dh_uis']])
def nooverlap(a):
    selected=[]
    for _,g in a.sort_values('start').groupby('code'):
        end=-1
        for row in g.itertuples():
            if row.start>end:
                selected.append(row.Index)
                end=row.end
    return a.loc[selected]
rows=[]; comparisons=[]
for stage,a in d.groupby('stage'):
    cuts=a[a.dg<0]
    print(stage,cuts.required.describe(),cuts[['dg','dh','h0','g0']].median())
    for name,q in [('all',cuts),('5%',cuts[cuts.ggrowth<=-5]),('disjoint',nooverlap(cuts)),('strict',cuts[cuts.strict_three]),('complete',cuts[cuts.complete_three])]:
        p=q.groupby('code').full.mean()*100
        loo=(p.sum()-p)/(len(p)-1)
        rows.append(dict(stage=stage,rule=name,countries=len(p),cuts=len(q),rise=(q.dh>0).sum(),full=q.full.sum(),totals=(q.dtotal>0).sum(),mean=p.mean(),lo=loo.min(),hi=loo.max()))
    for band in [2,5]:
        for code,g in a.groupby('code'):
            pairs=[(abs(x.start-y.start),x.start,y.start,x.dh,y.dh,x.dh-y.dh) for x in g[g.ggrowth<=-5].itertuples() for y in g[abs(g.ggrowth)<band].itertuples() if abs(x.start-y.start)>3]
            if pairs:comparisons.append((stage,band,code,*min(pairs)))
r=pd.DataFrame(rows)
print(r.round(2).to_string(index=False))
r.to_csv('comparison.csv',index=False)
b=pd.DataFrame(comparisons,columns='stage band code distance cut stable dh_cut dh_stable difference'.split())
b.to_csv('pairs.csv',index=False)
print(b.to_string(index=False))
print(d.query('stage=="secondary" & ((code=="AUT" & start==2016) | (code=="EST" & start==2013))').T)
fig,axs=plt.subplots(1,3,figsize=(7.2,2.9),layout='constrained')
for ax,(stage,a) in zip(axs,d[d.dg<0].groupby('stage')):
    ax.set_xlim(-4,200); ax.set_ylim(-65,268)
    ax.fill_between([0,200],[0,200],268,color='#e1efec')
    ax.axhline(0,color='#768895',lw=.7)
    ax.plot([0,200],[0,200],lw=.8,color='#12665E')
    for full,c,m in [(False,'#162E42','o'),(True,'#B34E30','D')]:
        q=a[a.full==full]
        ax.scatter(-q.dg,q.dh,s=22,c=c,marker=m,edgecolor='white',linewidth=.4,alpha=.88,zorder=3)
    ax.set_title(f'{stage.title()}  ({len(a)})',color='#162E42',fontsize=11,weight='bold',loc='left')
    ax.spines[['top','right']].set_visible(False)
    ax.spines[['bottom','left']].set_color('#768895')
    ax.tick_params(labelsize=9,length=3)
    if stage!='primary':ax.set_yticklabels([])
    print(stage,-a.dg.min(),a.dh.min(),a.dh.max())
axs[0].set_ylabel('Household change ($)',fontsize=10)
fig.supxlabel('Reduction in direct government payments ($ per resident)',fontsize=10)
fig.savefig('figures/replacement.pdf',metadata={'CreationDate':None})
