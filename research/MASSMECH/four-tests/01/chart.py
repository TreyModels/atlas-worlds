"""Country-level retrospective estimates from run_new.py, unchanged scale for all systems."""
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.lines import Line2D
from matplotlib.transforms import blended_transform_factory
import numpy as np
import pandas as pd

d=pd.read_csv('results/predictions.csv').query("variant=='secondary'").sort_values('p0')
navy,teal,rust='#162E42','#12665E','#AC452A'
plt.rcParams.update({'font.size':9.1,'pdf.fonttype':42,'text.color':navy,'axes.labelcolor':navy,
                     'xtick.color':navy,'ytick.color':navy})
fig=plt.figure(figsize=(6.2,6.45))
ax=fig.add_axes([.345,.087,.493,.819])
trans=blended_transform_factory(ax.transAxes,ax.transData)
ax.set(xlim=(-36,24),ylim=(-2.4,len(d)+.75),yticks=[],xticks=np.arange(-30,21,10))
for spine in ax.spines.values(): spine.set_visible(False)
ax.tick_params(length=0,pad=5)
for x in ax.get_xticks(): ax.axvline(x,color='#A0ACB1' if not x else '#506170',lw=.42 if x else .92,alpha=.65)
ax.set_xlabel('Change in gap (percentage points)',labelpad=7)
for y,label in [(len(d)-.34,'Below 5%'),(len(d)-12.62,'At least 5%')]:
    ax.text(-.68,y,label,transform=trans,va='center',color=teal,weight='bold')
    ax.plot([-.29,1.31],[y,y],transform=trans,color='#A3B4B8',lw=.6,clip_on=False)
for i,t in enumerate(d.itertuples()):
    y=len(d)-1.65-i-1.23*(not t.low)
    ax.text(-.68,y,t.country+('*' if t.overlap else ''),va='center',transform=trans,fontsize=8.55)
    ax.text(-.055,y,f'{100*t.p0:.1f}%',ha='right',va='center',transform=trans,fontsize=8.5)
    ax.plot([t.actual,t.fixed],[y,y],color='#768990',lw=1)
    ax.scatter(t.fixed,y,marker='D',s=18,edgecolor=rust,facecolor='white',zorder=3,lw=1.1)
    ax.scatter(t.actual,y,s=28,color=navy,zorder=4,edgecolor='white',lw=.45)
    reversal=t.actual>0 and t.d_logOR<0
    ax.text(1.3,y,f'{np.exp(t.d_logOR):.2f}' if t.interior else '—',ha='right',transform=trans,
            va='center',color=teal if reversal else navy,weight='bold' if reversal else 'normal')
for x,label,align in [(-.68,'System','left'),(-.055,'Start','right'),(1.30,'Odds ratio\nfinal / initial','right')]:
    ax.text(x,1.012,label,transform=ax.transAxes,weight='bold',ha=align,fontsize=8.7)
ax.legend(handles=[Line2D([],[],marker='o',ls='',color=navy,label='Observed',ms=5.5),
                   Line2D([],[],marker='D',ls='',color=rust,mfc='white',label='Fixed rule',ms=4.5)],
          loc='lower center',bbox_to_anchor=(.48,1.001),frameon=False,ncol=2,handlelength=1,
          handletextpad=.35,columnspacing=1,fontsize=8.8,borderaxespad=0)
fig.savefig('figures/transfer.pdf',metadata={'CreationDate':None})
