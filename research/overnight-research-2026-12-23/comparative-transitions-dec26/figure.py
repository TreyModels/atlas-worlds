"""Country distributions of the completion gap, on matched source support."""
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from transitions import OUT

data=pd.read_csv(OUT/'within_survey_gaps.csv')
fig,ax=plt.subplots(figsize=(8.8,4.3))
fig.subplots_adjust(left=.18,right=.95,top=.75,bottom=.29)
fig.text(.04,.92,'Who completes each level?',fontsize=19,weight='bold')
fig.text(.04,.83,'Completion among the richest fifth minus completion among the poorest fifth',fontsize=12)
for i,(level,label) in enumerate([('CR.3','Upper secondary'),('CR.2','Lower secondary'),('CR.1','Primary')]):
    g=data[level].to_numpy()
    # Deterministic jitter changes only vertical position, not the estimate.
    jitter=np.random.default_rng(810+i).uniform(-.17,.17,len(g))
    ax.scatter(g,i+jitter,s=13,color='#567b86',alpha=.45,edgecolor='none')
    median=np.median(g)
    ax.plot(median,i,marker='D',color='#8d3719',ms=8)
    ax.text(median,i+.23,f'{median:.0f} points',ha='center',fontsize=10,weight='bold',color='#762e14')
ax.set_ylim(-.45,2.5)
ax.set_xlim(-5,80)
ax.set_yticks([0,1,2],['Upper secondary','Lower secondary','Primary'])
ax.axvline(0,ls='--',lw=.7,color='#666')
ax.set_xlabel('Completion gap (percentage points)')
ax.grid(axis='x',alpha=.17)
ax.spines[['left','top','right']].set_visible(False)
ax.tick_params(axis='y',length=0)
fig.text(.04,.12,'Each dot is one of 117 countries or territories. Diamonds show unweighted country medians.',fontsize=9.5)
fig.text(.04,.058,'Latest common survey or source per country, 2010–24. The three levels refer to different age cohorts. Source: UNESCO UIS.',fontsize=9)
fig.savefig(OUT/'completion_gaps.png',dpi=170)
fig.savefig(OUT/'completion_gaps.pdf')
