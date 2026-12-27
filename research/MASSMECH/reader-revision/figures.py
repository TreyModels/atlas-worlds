"""Render the two revised figures directly from their result files."""
from pathlib import Path
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.lines import Line2D
import numpy as np
import pandas as pd
root=Path(__file__).resolve().parent
plt.rcParams.update({'font.family':'DejaVu Sans','font.size':9,'axes.spines.top':False,'axes.spines.right':False})
ink='#145774'; rust='#9c4b21'; grey='#606776'
def bars(ax,df,x,y,lo,hi,color,marker):
    ax.hlines(y,df[lo],df[hi],color=color,linewidth=1.0)
    ax.scatter(df[x],y,color=color,marker=marker,s=19,zorder=3)
data=pd.read_csv(root/'intake-estimates.csv')
fig,axes=plt.subplots(1,2,figsize=(7.0,2.85),sharex=True,sharey=True)
handles=[]
for label,color,marker,offset,name in [('all__with_rolls',ink,'o',-.19,'Intake model with secondary rolls'),('all__without_rolls',rust,'s',0,'Intake model without rolls'),('reported__reported_only',grey,'D',.19,'All intake dates reported')]:
    handles.append(Line2D([],[],marker=marker,ls='',color=color,label=name))
    for ax,direction,title in zip(axes,['primary_first','secondary_first'],['Primary intake first','Secondary rolls first']):
        frame=data[(data.test==label)&(data.direction==direction)].sort_values('gap')
        bars(ax,frame,'effect',frame.gap+offset,'low','high',color,marker)
        ax.set_title(title,fontsize=9);ax.grid(axis='x',alpha=.16);ax.axvline(0,color='#666',lw=.6)
axes[0].set_yticks([0,1,2],['Shared year','Distinct endpoints','Full year between']);axes[0].invert_yaxis()
fig.legend(handles=handles,loc='upper center',ncol=2,fontsize=7,frameon=False)
fig.supxlabel('Difference in later three-year growth factor (%)',fontsize=9)
fig.subplots_adjust(left=.18,right=.99,bottom=.19,top=.68,wspace=.07)
fig.savefig(root/'intake-figure.png',dpi=270,bbox_inches='tight');plt.close(fig)

ev=pd.read_csv(root/'inputs/e8_event_SE.PRM.ENRR_verified8.csv')
f=pd.read_csv(root/'fee-estimates.csv')
fig,(a,b)=plt.subplots(1,2,figsize=(7.0,3.0),gridspec_kw={'width_ratios':[1.22,1]})
a.errorbar(ev.event,ev.att,yerr=[ev.att-ev.ci_lo,ev.ci_hi-ev.att],fmt='o',color=ink,ms=3,lw=1.1)
a.scatter([-1],[0],facecolor='white',edgecolor=ink,s=24,zorder=3)
a.axvline(-1,color='#999',lw=.7,ls=':');a.axhline(0,color='#777',lw=.7);a.set_xticks([-5,-3,-1,0,2,4,6]);a.set_xlabel('Years from fee abolition');a.set_ylabel('Enrolment difference (pp)');a.set_title('Published event-year estimates',fontsize=9)
rows=f.query("exclude and matched and stat=='years_1_to_6'").sort_values('base',ascending=False)
bars(b,rows,'value',np.arange(3),'low','high',rust,'s')
b.set_yticks(range(3),['1 year','3 years','5 years']);b.invert_yaxis();b.set_xlabel('Enrolment difference (pp)');b.set_ylabel('Baseline before reform');b.axvline(0,color='#777',lw=.7);b.set_title('Average over years 1–6',fontsize=9)
for ax in (a,b): ax.grid(alpha=.13)
fig.tight_layout();fig.savefig(root/'fee-figure.png',dpi=270,bbox_inches='tight');plt.close(fig)
