"""Show matched birth-cohort rates and the job composition calculation."""
from pathlib import Path
import pandas as pd
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
root=Path(__file__).resolve().parent
d=pd.read_csv(root/'paths.csv').query("scope=='all'").set_index('metric')
parts=pd.read_csv(root/'accounting.csv').query("group=='all'").set_index('outcome')
plt.rcParams.update({'font.family':'DejaVu Sans','pdf.fonttype':42,'font.size':10,'axes.spines.top':False,'axes.spines.right':False,'axes.spines.left':False})
ink,grey,blue,orange='#152c43','#536475','#17638c','#b74d1f'
fig=plt.figure(figsize=(10,6.3))
fig.text(.055,.925,'What changes between ages 20–24 and 25–29?',weight='bold',fontsize=18.5,color=ink)
fig.text(.055,.865,'The same birth cohorts five years later, 1,032 survey pairs in 91 countries',fontsize=11,color=grey)
ax=fig.add_axes([.30,.48,.62,.29])
ax.set(xlim=(0,83),ylim=(-.6,3.65),yticks=[3,2,1,0])
ax.set_yticklabels(['Unemployment rate','Share working','Share in wage jobs','Share in high-skilled jobs'])
ax.tick_params(axis='y',length=0,pad=10)
ax.set_axisbelow(True)
ax.grid(axis='x',color='#e3e7eb')
for i,k in enumerate(['u_t','e_t','paid_pop','skill_pop']):
    row=d.loc[k]
    y=3-i
    ax.plot([row.early,row.late],[y,y],color='#bcc9d2',lw=2)
    for col,color,marker,label in [('early',blue,'o','Ages 20–24'),('late',orange,'s','Ages 25–29')]:
        val=row[col]
        ax.scatter(val,y,color=color,s=48,marker=marker,label=label if i==0 else None,zorder=4)
        dx=-8 if val==min(row.early,row.late) else 8
        ax.annotate(f'{val:.1f}%',(val,y),xytext=(dx,0),textcoords='offset points',va='center',ha='right' if dx<0 else 'left',color=color,fontsize=9.5)
ax.legend(loc='lower center',bbox_to_anchor=(.5,1),ncol=2,frameon=False)
fig.text(.055,.367,'Where the increase came from',fontsize=13,color=ink,weight='bold')
by=fig.add_axes([.30,.15,.62,.155])
by.set(xlim=(0,18),ylim=(-.6,1.65),yticks=[1,0])
by.set_yticklabels(['Wage jobs','High-skilled jobs'])
by.tick_params(axis='y',length=0,pad=10)
by.set_axisbelow(True)
by.grid(axis='x',color='#e3e7eb')
for i,k in enumerate(['paid','skill']):
    row=parts.loc[k]
    y=1-i
    by.barh(y,row.employment,color=blue,height=.47,label='More of the cohort working' if not i else None)
    by.barh(y,row.job_mix,left=row.employment,color=orange,height=.47,label='Changing mix of jobs' if not i else None)
    by.text(row.employment/2,y,f'{row.employment:.1f}',color='white',va='center',ha='center',weight='bold')
    if i:by.text(row.employment+row.job_mix/2,y,f'{row.job_mix:.1f}',color='white',va='center',ha='center',weight='bold')
    else:by.text(row.total+.2,y,'+0.1',color=orange,va='center',weight='bold',fontsize=9)
by.legend(loc='lower center',bbox_to_anchor=(.5,1),ncol=2,frameon=False,fontsize=9)
by.set_xlabel('Change in share of the cohort (percentage points)',fontsize=9.5)
fig.text(.055,.054,'Unemployment is a share of the labour force. The other rates use the whole age group. Wage jobs and high-skilled jobs overlap.',fontsize=8.6,color=grey)
fig.text(.055,.022,'Source  ILOSTAT, same-source surveys. Country-weighted averages. MASSMECH calculations.',fontsize=8.6,color=grey)
for ext in ['png','pdf']:
    fig.savefig(root/('transition.'+ext),dpi=170,metadata={'CreationDate':None,'ModDate':None} if ext=='pdf' else None)
