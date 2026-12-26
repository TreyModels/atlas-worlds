from pathlib import Path
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import pandas as pd

out=Path(__file__).resolve().parent
d=pd.read_csv(out/'goal_timing.csv').query("source=='UIS_modelled_completion' and width==4 and sample=='available'")
fig, axes=plt.subplots(1,2,figsize=(9,3.9),sharey=True)
for ax,(year,g) in zip(axes,d.groupby('year')):
    for j,row in enumerate(g.sort_values('series').itertuples()):
        ax.plot([0,1],[row.mean_pre,row.mean_post],marker='o',color=['#11656b','#a04e28','#5f5696'][j],linewidth=2.6,label=['Primary','Lower secondary','Upper secondary'][j])
    ax.set_title(str(year),loc='left',fontweight='bold')
    ax.set_xticks([0,1],['Four years before','Four years after'])
    ax.set_xlim(-.12,1.12)
    ax.spines[['right','top']].set_visible(False)
    ax.grid(axis='y',alpha=.2)
axes[0].set_ylabel('Annual gain in completion (percentage points)')
axes[1].legend(loc='lower left',frameon=False,fontsize=9)
axes[0].set_ylim(0,.85)
fig.suptitle('Completion was rising before both global agreements',fontweight='bold')
fig.text(.08,.02,'UIS modelled estimates. Equal weight per system. Primary N = 164, lower and upper secondary N = 160.',fontsize=8)
fig.tight_layout(rect=(0,.07,1,.93))
fig.savefig(out/'goal_timing.png',dpi=180,bbox_inches='tight')
