"""Plot unconnected repeated survey estimates with pointwise survey intervals."""
from pathlib import Path
import matplotlib as mpl
mpl.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.ticker import PercentFormatter
import pandas as pd
p=Path(__file__).resolve().parent
mpl.rcParams.update({'pdf.fonttype':42,'font.family':'DejaVu Sans','font.size':10,'axes.linewidth':0.5})
d=pd.read_csv(p/'dhs.csv').query("age=='25-34'")
z=pd.read_csv(p/'differences.csv').query("age=='25-34' and first==1993 and last==2022 and group=='top40 minus bottom40'").set_index('measure')
navy='#16354A'
teal='#007569'
rust='#A74516'
fig,axs=plt.subplots(1,2,figsize=(11.4,5.9))
fig.subplots_adjust(left=.06,right=.985,top=.725,bottom=.258,wspace=.155)
fig.text(.06,.928,'Where did the schooling gap narrow in the Philippines?',size=19,color=navy,weight='bold')
fig.text(.06,.868,'Share of adults aged 25–34 who reached each level, by household assets at the time of the survey',color=navy,size=12)
for i,(k,title) in enumerate([('secondary_or_more','Completed secondary or went further'),('higher','Went beyond secondary')]):
    ax=axs[i]
    ax.set_title(title,loc='left',size=13,color=navy,pad=12,weight='bold')
    ax.set_xlim(1991.5,2033)
    ax.set_ylim(0,100)
    ax.set_yticks(range(0,101,20))
    ax.yaxis.set_major_formatter(PercentFormatter(decimals=0))
    ax.set_xticks([1993,1998,2003,2008,2013,2017,2022])
    ax.tick_params(length=0,labelsize=9,colors='#445766',pad=6)
    for s in ax.spines.values():s.set_visible(False)
    ax.set_axisbelow(True)
    ax.yaxis.grid(color='#D7E0E3',lw=.7)
    for g,label,col,m in [('top40','Top 40%',teal,'o'),('bottom40','Bottom 40%',rust,'s')]:
        a=d[(d.measure==k)&(d.group==g)].sort_values('year')
        ax.errorbar(a.year,a.pct_or_gap,yerr=[a.pct_or_gap-a.lo,a.hi-a.pct_or_gap],fmt=m,color=col,ms=5.1,lw=1.3,capsize=4)
        last=a.pct_or_gap.iloc[-1]
        ax.text(2023.4,last,label+'\n'+f'{last:.1f}%',color=col,va='center',size=10,weight='bold')
        first=a.pct_or_gap.iloc[0]
        ax.text(1993,first+5.5,f'{first:.1f}%',color=col,ha='center',size=9)
    c=z.loc[k]
    direction='narrowed' if c.change_pp<0 else 'widened'
    ax.text(0,-.209,f'The gap {direction} by {abs(c.change_pp):.1f} percentage points.',transform=ax.transAxes,color=navy,weight='bold',size=11)
fig.text(.06,.085,'Philippine Demographic and Health Surveys, 1993–2022. Bars show pointwise 95% confidence intervals. The 1998 survey',size=10,color=navy)
fig.text(.06,.046,'has no separate completed-secondary cases in the recode. Education beyond secondary includes people without degrees.',size=10,color=navy)
fig.savefig(p/'wealth.pdf',metadata={'CreationDate':None,'ModDate':None})
fig.savefig(p/'wealth.png',dpi=165)
