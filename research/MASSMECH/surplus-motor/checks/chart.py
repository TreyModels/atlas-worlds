from pathlib import Path
import pandas as pd
import numpy as np
import matplotlib as mpl
mpl.use("Agg")
import matplotlib.pyplot as plt
P=Path(__file__).resolve().parent
mpl.rcParams.update({'font.size':9,'font.family':'DejaVu Sans','pdf.fonttype':42,'svg.fonttype':'none','svg.hashsalt':'motor'})
ink='#162E42';teal='#09655D';gold='#9A421E'
df=pd.read_csv(P/'paired.csv').query("run=='additional'")
fig=plt.figure(figsize=(6.18,3.08))
ax=fig.add_axes([.26,.14,.51,.69])
ax.set(xlim=(-2,102),ylim=(-.55,4.6),yticks=[],xticks=[0,25,50,75,100])
ax.tick_params(length=0,pad=6,colors=ink,labelsize=8)
ax.set_xticklabels(['0','25','50','75','100%'])
ax.grid(axis='x',color='#d6e0e2',lw=.6)
for s in ax.spines.values():s.set_visible(False)
def txt(x,y,s,**kw): ax.text(x,y,s,transform=ax.get_yaxis_transform(),va='center',clip_on=False,**kw)
txt(-.49,5.25,'Assigned gain',color=ink,weight='bold')
txt(.50,5.25,'Share flagged (percent)',ha='center',weight='bold',color=ink)
for x,c,lab in [(1.15,teal,'Without'),(1.41,gold,'With')]:
    txt(x,5.25,lab,ha='right',color=c,weight='bold')
for y,(key,title) in zip([4,3,2,.7,-.18],[('2pct','2%'),('5pct','5%'),('10pct','10%'),('delayed','10% delayed'),('zero','False alarms')]):
    txt(-.49,y,title,color=ink)
    a=df[df.scenario==key].set_index('metric')
    ax.plot(100*a.loc[['base','trend'],'mean'],[y+.115,y-.115],lw=1,color='#899da3',zorder=2)
    for k,c,m,x,dy in [('base',teal,'o',1.15,.115),('trend',gold,'s',1.41,-.115)]:
        v=a.loc[k]
        ax.plot([100*v.lo,100*v.hi],[y+dy]*2,color=c,lw=1.2)
        ax.plot(100*v['mean'],y+dy,marker=m,color=c,ms=4.9)
        txt(x,y,f"{v['mean']*100:.2f}",ha='right',color=c)
ax.axhline(.26,color='#b7c6ca',lw=.7)
ax.axhline(1.35,color='#b7c6ca',lw=.7)
ax.plot(.13,-.17,'o',color=teal,transform=ax.transAxes,clip_on=False,ms=5)
ax.plot(.73,-.17,'s',color=gold,transform=ax.transAxes,clip_on=False,ms=5)
for x,c,l in [(.17,teal,'Without country trends'),(.77,gold,'With country trends')]:
    ax.text(x,-.17,l,color=c,transform=ax.transAxes,va='center',fontsize=8)
for ext in ['pdf','svg','png']:
    fig.savefig(P.parent/'figures'/('07-recovery.'+ext),dpi=175,bbox_inches='tight',pad_inches=.05)
