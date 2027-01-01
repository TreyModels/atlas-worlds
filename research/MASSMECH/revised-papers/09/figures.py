import matplotlib.pyplot as plt
import pandas as pd,numpy as np
plt.rcParams.update({'font.size':10,'pdf.fonttype':42,'axes.spines.top':False,'axes.spines.right':False,'axes.spines.left':False})
d=pd.read_csv('scores.csv').query("sample=='common'")
for plot in ['errors','differences']:
    fig,ax=plt.subplots(figsize=(6.6,3.5))
    order=['flat','drift','ridge','progression','network','hybrid']
    if plot=='differences':
        order.remove('network')
        ax.axvline(0,color='#333333',lw=.9)
    y=np.arange(len(order))
    for s,offset,color,marker,label in [('lower',-.16,'#00645e','o','Lower secondary · 84 systems'),('upper',.16,'#a54514','s','Upper secondary · 82 systems')]:
        v=d[d.stage==s].set_index('model').loc[order]
        if plot=='errors':
            ax.barh(y+offset,v.mae,height=.29,color=color,label=label,hatch='//' if s=='upper' else None,edgecolor='white',linewidth=.3)
            for j,a in enumerate(v.mae):ax.text(a+.2,j+offset,f'{a:.2f}',va='center',fontsize=9)
            ax.set_xlim(0,21)
            ax.set_xlabel('Mean absolute error in three-year growth (log points)')
        else:
            ax.errorbar(v.difference,y+offset,xerr=[v.difference-v.lo,v.hi-v.difference],fmt=marker,color=color,capsize=2,label=label)
            ax.set_xlabel('Network error minus comparison error (log points)')
    ax.set_yticks(y,[m.title() for m in order])
    ax.invert_yaxis()
    ax.tick_params(axis='y',length=0)
    ax.set_axisbelow(True)
    ax.grid(axis='x',color='#dedede',lw=.6)
    ax.legend(ncol=2,loc='lower center',bbox_to_anchor=(.5,1),frameon=False,fontsize=9)
    fig.tight_layout()
    fig.savefig('figures/'+plot+'.pdf')
    fig.savefig('figures/'+plot+'.png',dpi=180)
