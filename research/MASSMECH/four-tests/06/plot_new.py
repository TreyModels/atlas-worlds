"""Vector figures for the grouping experiment, from aggregate block results."""
import matplotlib as mpl
mpl.use('Agg')
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
navy,teal,rust='#162E42','#10645D','#AA4222'
mpl.rcParams.update({'font.size':9,'pdf.fonttype':42,'axes.spines.top':False,'axes.spines.right':False,
                     'axes.spines.left':False,'axes.edgecolor':'#97a8b3','text.color':navy,'xtick.color':navy,
                     'ytick.color':navy,'axes.labelcolor':navy,'axes.axisbelow':True})
data=pd.read_csv('new_results.csv')
def get(shock,shape,dose,method,measure):
    a=data.query('shock==@shock & assignment==@shape & method==@method & dose==@dose & measure==@measure')
    assert len(a)==1
    return a[['mean','mcse']].values[0]
fig,axes=plt.subplots(1,2,figsize=(6.18,3.01),sharey=True)
fig.subplots_adjust(left=.23,right=.98,bottom=.24,top=.85,wspace=.12)
for ax,design,title in zip(axes,['independent','shared'],['Country shocks only','Shared shocks included']):
    ax.set_title(title,fontsize=9.3,fontweight='bold',color=navy)
    ax.axvline(0,color=navy,linewidth=.8)
    ax.set_xlim(-3.5,4.2)
    ax.set_xticks([-3,-2,-1,0,1,2,3,4])
    ax.set_ylim(4.55,-.55)
    ax.grid(axis='x',color='#d9e3e6',linewidth=.55)
    ax.tick_params(axis='y',length=0)
    yt=np.arange(5)
    ax.set_yticks(yt,['No difference','Asia vs rest','Asia vs Africa¹','Initial enrolment','Random signs'])
    for ix,(measure,label,m,color) in enumerate([('gain','Estimated slopes','o',teal),('true_gain','Assigned slopes','s',rust)]):
        vals=np.array([get(design,shape,0 if shape=='zero' else 2,'learned',measure)
                       for shape in ['zero','binary','regional','school','random']])*1.e4
        ax.errorbar(vals[:,0],yt+(.105 if ix else -.105),xerr=1.96*vals[:,1],
                    color=color,label=label,fmt=m,ms=4,capsize=2,lw=1)
fig.text(.6,.095,'Reduction in mean squared error (squared log points)',ha='center')
axes[0].legend(ncol=2,loc='lower center',bbox_to_anchor=(1.08,-.465),frameon=False,handletextpad=.2)
fig.savefig('figures/accuracy.pdf',metadata={'CreationDate':None})
plt.close(fig)
fig,ax=plt.subplots(figsize=(6.18,2.72))
fig.subplots_adjust(left=.26,right=.977,bottom=.19,top=.80)
ax.set_xlim(-1,71)
ax.set_ylim(5.55,-.55)
ax.grid(axis='x',color='#d9e3e6')
ax.axvline(5,color=navy,ls=':',linewidth=.9)
ax.set_xlabel('Repetitions above cutoff (%)')
ax.set_yticks(np.arange(6),['Asia vs rest','Learned partition','Regional shrinkage','Initial enrolment','Asia vs Africa','Dispersion'])
ax.tick_params(axis='y',length=0)
for ix,(scenario,label,m,color) in enumerate([('independent','Country shocks only','o',teal),('shared','Shared shocks included','s',rust)]):
    vals=np.array([get(scenario,'binary',2,method,'reject') for method in ['Asia','learned','shrink','initial','contrast','dispersion']])
    ax.errorbar(vals[:,0],np.arange(6)+(.125 if ix else -.125),xerr=1.96*vals[:,1],fmt=m,ms=4,capsize=2,lw=1,
                color=color,label=label)
ax.legend(ncol=2,loc='lower center',bbox_to_anchor=(.41,1.01),frameon=False,handletextpad=.2,columnspacing=1.)
fig.savefig('figures/detection.pdf',metadata={'CreationDate':None})
