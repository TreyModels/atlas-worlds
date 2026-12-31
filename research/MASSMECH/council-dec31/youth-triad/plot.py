"""Plot differences between growth periods with falling and rising adult employment."""
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import pandas as pd
from pathlib import Path
root=Path(__file__).resolve().parent
d=pd.read_csv(root/'growth.csv').query("scope=='all'").set_index('measure')
plt.rcParams.update({'font.family':'DejaVu Sans','font.size':10,'pdf.fonttype':42,
                     'axes.spines.top':False,'axes.spines.right':False,'axes.spines.left':False})
blue,orange,ink,grey='#17638c','#b64c1d','#152c43','#526374'
fig=plt.figure(figsize=(10.2,6.2))
fig.text(.055,.919,'When GDP per person grew but adult employment fell',fontsize=18,color=ink,weight='bold')
fig.text(.055,.85,'Difference from periods when both grew in the same 73 countries',fontsize=12,color=grey)
ax=fig.add_axes([.275,.234,.65,.535])
ax.set_ylim(-.55,2.65)
ax.set_xlim(-3.25,4.25)
ax.set_yticks([2,1,0],['Youth unemployment','Upper-secondary enrolment','Tertiary enrolment'])
ax.tick_params(axis='y',length=0,pad=12,labelcolor=ink)
ax.tick_params(axis='x',labelcolor=grey)
ax.set_xticks(range(-3,5))
ax.set_xlabel('Difference in three-year changes (percentage points)',labelpad=9,color=ink)
ax.axvline(0,color='#8495a1',lw=1.1)
ax.set_axisbelow(True)
ax.grid(axis='x',color='#e3e7eb')
for i,k in enumerate(['youth','upper','college']):
    for j,(period,color,sym,label) in enumerate([('prior',grey,'s','Previous three years'),('during',orange,'o','During growth'),('later',blue,'^','Next three years')]):
        v=d.loc[period+'_'+k]
        ax.errorbar(v.adj_estimate,2-i+(1-j)*.22,xerr=[[v.adj_estimate-v.adj_low],[v.adj_high-v.adj_estimate]],
                    color=color,marker=sym,markersize=6,capsize=3,linewidth=1.6,linestyle='none',label=label if i==0 else None)
ax.legend(loc='lower center',bbox_to_anchor=(.5,1.01),ncol=3,frameon=False,fontsize=9.5)
fig.text(.055,.09,'Adult employment is the share of people aged 25 and over working. School measures are gross enrolment ratios.',fontsize=9,color=grey)
fig.text(.055,.054,'Estimates adjust for GDP growth, initial levels, population changes, country and year. Bars show 95% country-clustered intervals.',fontsize=9,color=grey)
fig.text(.055,.018,'Source  ILOSTAT, World Bank and UNESCO Institute for Statistics. MASSMECH calculations, 735 overlapping periods.',fontsize=9,color=grey)
for ext in ['png','pdf']:
    fig.savefig(root/('growth.'+ext),dpi=170,metadata={'CreationDate':None,'ModDate':None} if ext=='pdf' else None)
