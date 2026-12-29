"""Vector figures for the two simulation designs. All values are percentages."""
from pathlib import Path
import numpy as np
import pandas as pd
import matplotlib as mpl
mpl.use('Agg')
import matplotlib.pyplot as plt
P=Path(__file__).resolve().parent
out=P.parent/'figures'
ink='#182F42'; blue='#165884'; rust='#A63E1E'; gray='#516678'
mpl.rcParams.update({'pdf.fonttype':42,'svg.fonttype':'none','svg.hashsalt':'motor','font.family':'DejaVu Sans','font.size':8.6,'text.color':ink})
def save(fig,name):
    for ext in ('svg','pdf','png'):
        fig.savefig(out/(name+'.'+ext),dpi=200,facecolor='white')
    plt.close(fig)
def label(ax,x,y,s,c=ink,size=8.6,ha='left',weight='normal'):
    ax.text(x,y,s,ha=ha,va='center',color=c,fontsize=size,fontweight=weight,clip_on=False)
def canvas(height,top):
    fig=plt.figure(figsize=(6.2,height))
    ax=fig.add_axes([0,0,1,1],xlim=(0,446),ylim=(0,top))
    ax.axis('off')
    return fig,ax
d=pd.read_csv(P/'paired.csv').query('run=="additional"').set_index(['scenario','metric'])
fig,ax=canvas(3.73,269)
for x,c,mark,txt in [(113,blue,'o','Without country trends'),(277,rust,'s','With country trends')]:
    ax.scatter(x,259,marker=mark,s=24,color=c)
    label(ax,x+8,259,txt,c,8.6)
for y,txt in [(230,'A    Same direction across countries'),(108,'B    Opposite directions across groups'),(42,'C    No assigned effect')]:
    ax.axhspan(y-9,y+9,color='#EDF3F5',lw=0)
    label(ax,4,y,txt,ink,8.8,weight='bold')
for q in [0,25,50,75,100]:
    x=142+1.90*q
    label(ax,x,245,str(q)+'%',gray,7.6,'center')
    for a,b in [(118,220),(52,98),(5,32)]:ax.plot([x,x],[a,b],color='#D5DFE4',lw=.65,zorder=0)
for k,y,title in [('2pct',208,'2% gain'),('5pct',183,'5% gain'),('10pct',158,'10% gain'),('delayed',132,'10% gain, five-year lag'),('regional',86,'Asia and Africa'),('income',63,'Lower and higher income'),('zero',17,'False alarms')]:
    label(ax,4,y,title)
    for key,c,mark,dy,col in [('base',blue,'o',3.6,389),('trend',rust,'s',-3.6,444)]:
        v=d.loc[(k,key)]
        x=142+190*v['mean']
        ax.plot([142,x],[y+dy]*2,color=c,alpha=.7,lw=1.7,solid_capstyle='butt')
        ax.scatter(x,y+dy,s=17,marker=mark,color=c,zorder=3)
        label(ax,col,y,f"{100*v['mean']:.2f}%",c,8.3,'right','bold')
for x,c,mark in [(370,blue,'o'),(425,rust,'s')]:ax.scatter(x,245,s=21,marker=mark,color=c)
save(fig,'07-recovery')
d=pd.read_csv(P/'macro.csv').query('target>0')
fig,ax=canvas(2.85,206)
for x,c,mark,txt in [(78,blue,'o','Individual test'),(228,rust,'s','After Holm adjustment')]:
    ax.scatter(x,196,s=22,color=c,marker=mark)
    label(ax,x+9,196,txt,c)
label(ax,2,173,'Assigned r',weight='bold')
label(ax,207,173,'Share detected',ha='center',weight='bold')
label(ax,395,173,'Mean',ha='center',weight='bold')
for q in [0,25,50,75,100]:
    x=75+2.64*q
    label(ax,x,10,str(q)+'%',gray,8,'center')
    ax.plot([x,x],[21,160],lw=.65,color='#CBD7DF')
for y,q in zip([144,109,74,39],[.05,.10,.20,.30]):
    label(ax,25,y,f'{q:.2f}',ha='center',size=9,weight='bold' if q==.10 else 'normal')
    if q==.10: ax.axhspan(y-17,y+17,color='#EDF3F5',lw=0,zorder=-1)
    for method,c,m,dy in [('individual',blue,'o',7),('Holm_one',rust,'s',-7)]:
        a=d.loc[(d.method==method)&(d.target==q),'fraction'].values*100
        assert len(a)==16
        xs=75+2.64*a
        ax.plot([xs.min(),xs.max()],[y+dy]*2,color=c,alpha=.6,lw=.85)
        ax.plot(np.quantile(xs,[.25,.75]),[y+dy]*2,color=c,lw=3.3,solid_capstyle='butt')
        ax.scatter(75+2.64*a.mean(),y+dy,marker=m,s=42,edgecolor='white',linewidth=.9,color=c,zorder=4)
        label(ax,418,y+dy,f'{a.mean():.1f}%',c,8.6,'right','bold')
save(fig,'06b-power')
