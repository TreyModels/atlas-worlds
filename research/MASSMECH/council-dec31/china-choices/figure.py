"""Show admissions separately from examination demand."""
from pathlib import Path
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import pandas as pd

root=Path(__file__).resolve().parent
d=pd.read_csv(root/'comparison.csv').set_index('year')
blue,orange,green,ink,grey='#16638c','#b74e18','#167864','#152c43','#5e6774'
plt.rcParams.update({'font.family':'DejaVu Sans','font.size':10,'pdf.fonttype':42,
                     'axes.spines.top':False,'axes.spines.right':False,'axes.spines.left':False,
                     'xtick.color':'#334760','ytick.color':'#334760'})
fig=plt.figure(figsize=(10,7.3))
fig.text(.065,.92,'China’s graduate admissions rose as exam registrations fell',fontsize=17,weight='bold',color=ink)
fig.text(.065,.862,'National totals by entry year, millions of people',fontsize=11,color=grey)
ax=fig.add_axes([.08,.26,.62,.54])
ax.set(xlim=(2018.8,2027.2),ylim=(0,5.2),xticks=d.index,yticks=range(6))
ax.set_xticklabels([str(i) for i in d.index],fontsize=9)
ax.yaxis.grid(color='#dfe4e8',lw=.8)
ax.set_axisbelow(True)
ax.tick_params(axis='y',length=0)
for key,colour,label,offset in [('exam',blue,'Master’s exam registrations',.30),
        ('qualified',orange,'Qualified civil service applicants',-.16),
        ('admissions',green,'Master’s admissions',0)]:
    s=d[key].dropna()/1e6
    ax.plot(s.index,s,color=colour,marker='o',markersize=5,lw=2.4)
    year=s.index[-1]
    ax.text(year+.18,s.iloc[-1]+offset,label+'\n'+f'{s.iloc[-1]:.2f} million',
            fontsize=10.2,weight='bold',color=colour,va='center',linespacing=1.45)
ax.text(2023,4.92,'4.74',color=blue,ha='center',weight='bold')
ax.text(2023,2.31,'2.60',color=orange,ha='center',weight='bold')
ax.text(2023,.83,'1.15',color=green,ha='center',weight='bold')
fig.text(.065,.138,'The two exam counts can include the same people. Master’s admissions also include entrants exempt from the exam.',fontsize=9,color=grey)
fig.text(.065,.096,'Applications usually open in the preceding autumn. The admissions series ends in 2025.',fontsize=9,color=grey)
fig.text(.065,.048,'Source  Ministry of Education and National Civil Service Administration, annual totals. MASSMECH calculations.',fontsize=9,color=grey)
for kind in ['png','pdf']:
    fig.savefig(root/('choices.'+kind),dpi=170,metadata={'CreationDate':None,'ModDate':None} if kind=='pdf' else None)
