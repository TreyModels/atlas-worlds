import matplotlib; matplotlib.use('Agg')
import matplotlib.pyplot as plt
import pandas as pd,numpy as np
navy,teal,rust="#162E42","#12665E","#B34E30"
plt.rcParams.update({'font.size':9.2,'axes.spines.top':False,'axes.spines.right':False,'axes.edgecolor':'#9DAAB2','axes.labelcolor':navy,'text.color':navy,'pdf.fonttype':42})
o=pd.read_csv('estimates.csv',index_col=0)
fig,ax=plt.subplots(figsize=(6.12,2.95))
y=np.arange(6)[::-1]
for opt,c,m,j in [('count',teal,'o',.13),('ratio',rust,'^',-.13)]:
 r=o.loc[[f'{opt} forward {h} {scope}' for h in [1,2,5] for scope in ['all','matched']]]
 ax.errorbar(r.pct,y+j,xerr=[r.pct-r.lo,r.hi-r.pct],fmt=m,color=c,capsize=2.6,label='Reconstructed count' if opt=='count' else 'Intake ratio')
ax.axvline(0,color=navy,lw=.7)
ax.set_yticks(y,['1 year   /  all 116','matched 85','2 years  /  all 113','matched 85','5 years  /  all 93','matched 85'])
for ypos in [1.5,3.5]:ax.axhline(ypos,color='#E0E5E5',lw=.6)
ax.set_xlabel('Change in mean squared error (%)')
ax.legend(loc='lower center',bbox_to_anchor=(.5,1),frameon=False,ncol=2)
fig.tight_layout(pad=.45);fig.savefig('figures/horizons.pdf')
fig,ax=plt.subplots(figsize=(6.12,2.84))
d=o.loc[[f'count forward {h} matched' for h in [1,2,5]]]
for key,col,m,label in [('naive',rust,'^','Current roll'),('base',navy,'s','Secondary trends'),('added',teal,'o','With primary intake')]:
 ax.plot([1,2,5],d[key+'_abs']/1000,marker=m,label=label,color=col,lw=1.2 if key!='added' else 2.3,ls={'base':'--','added':'-','naive':':'}[key])
ax.set(xlabel='Years ahead',xticks=[1,2,5],ylabel='Mean absolute error\n(thousands of pupils)',ylim=[0,250])
ax.legend(loc='lower center',ncol=3,bbox_to_anchor=(.5,1),frameon=False,columnspacing=1.2,handlelength=1.5)
fig.tight_layout(pad=.5);fig.savefig('figures/pupils.pdf')
