"""A one-page reading of the upper-secondary forecasts. All values come from released tables."""
from models import *
import matplotlib as mpl
mpl.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.lines import Line2D
mpl.rcParams.update({'font.family':'DejaVu Sans','pdf.fonttype':42,'font.size':9,'axes.spines.top':False,'axes.spines.right':False,'axes.spines.left':False,'axes.spines.bottom':False})
ink='#142f46';blue='#1d6c80';rust='#ad4726';light='#d8e0e2';grey='#435967'
fig=plt.figure(figsize=(8.5,10.5),facecolor='white')
def text(x,y,s,n=10,c=ink,w='normal',ha='left'):
    fig.text(x,y,s,va='top',ha=ha,color=c,fontsize=n,weight=w)
def rule(y):
    fig.add_artist(Line2D([.064,.94],[y,y],transform=fig.transFigure,color=light,lw=.8))
text(.064,.961,'MASSMECH     /     INTERNATIONAL COMPARISON                                     29 DECEMBER 2026',9,blue,'bold')
text(.064,.925,'Why did upper-secondary enrolment look flat?',20,ink,'bold')
text(.064,.884,'In 46 education systems, the gross enrolment ratio rose by an average of 0.08 percentage points\nover three years. The surplus motor predicted a rise of 4.05 points.',10.7)
rule(.834)
text(.064,.818,'A    The ratio rose in 29 systems and fell in 17',13,ink,'bold')
text(.064,.790,'Each bar shows the average three-year change in one system. A dot shows the model forecast.',9.7,grey)
z=pd.read_csv(R/'ratio_systems.csv').query("stage=='secondary'").sort_values('change')
a=fig.add_axes([.121,.569,.813,.199])
a.set_xlim(-.7,len(z)-.3);a.set_ylim(-16.7,18.5)
for y in [-15,-10,-5,0,5,10,15]:a.axhline(y,c=light if y else grey,lw=.5 if y else .85,zorder=0)
a.bar(np.arange(len(z)),z.change,color=np.where(z.change>0,blue,rust),width=.73,zorder=2)
a.scatter(np.arange(len(z)),z.motor,color=ink,s=21,edgecolor='white',lw=.6,zorder=3)
a.set_xticks(np.arange(len(z)),z.code,rotation=90,fontsize=6.4)
a.set_yticks([-15,-10,-5,0,5,10,15]);a.tick_params(length=0,pad=3,labelcolor=grey)
a.set_ylabel('Percentage points',labelpad=3,color=grey,fontsize=8.5)
text(.064,.521,'The 29 increases averaged 3.34 points. The 17 declines averaged 5.47 points. In seven systems with a\nfalling ratio, the number of students rose. The school-age population grew faster.',9.6)
rule(.476)
text(.064,.46,'B    How much did the number of students and the size of the age group change the ratio?',10.7,ink,'bold')
t=pd.read_csv(R/'ratio_summary.csv').query("unit=='systems' and ratio=='all'").set_index('stage')
labels=['Primary','Upper secondary','Tertiary']
for x,w in zip([.39,.57,.78,.926],['Systems','Student count','Age population','Net change']): text(x,.428,w,9,grey,'bold','right')
for i,s in enumerate(S):
    row=t.loc[s];y=.405-i*.026
    text(.069,y,labels[i],10,ink,'bold' if i==1 else 'normal')
    for x,k in zip([.39,.57,.78,.926],['n','roll_part','age_part','change']):
        text(x,y,str(int(row[k])) if k=='n' else ('%+.2f'%row[k]).replace('-','−'),10,ink,'bold' if i==1 else 'normal','right')
text(.065,.318,'The two contributions, in points, average the results of changing the count first and changing the age group first.\nThey sum to the change in the ratio before rounding. A growing age group lowers the ratio for a fixed count.',8.8,grey)
rule(.278)
text(.064,.262,'C    Did adding household, employer and state responses help?',12.2,ink,'bold')
text(.065,.234,'Change in mean absolute forecast error against the development model, in percentage points',9.5,grey)
a=fig.add_axes([.31,.096,.59,.10]);a.axvline(0,color=grey,lw=.9);a.set_xlim(-.6,1.25);a.set_ylim(-.55,2.55)
p=pd.read_csv(R/'paired.csv').query("reference=='development'").set_index('stage')
for i,s in enumerate(S):
    r=p.loc[s];y=2-i
    a.plot([-r.upper,-r.lower],[y,y],lw=1.7,color=blue);a.scatter(-r.gain,y,s=48,facecolor=ink,edgecolors='white',lw=.8,zorder=3)
    a.text(1.27,y,f'{-r.gain:+.2f}',color=ink,va='center',fontsize=9,weight='bold')
a.set_yticks([2,1,0],labels,color=ink);a.set_xticks([-.5,0,.5,1.0],['−0.5','0','+0.5','+1.0'],color=grey)
a.tick_params(length=0,pad=3)
text(.065,.062,'Positive values mean larger errors with the motor. Lines show approximate 95% simultaneous intervals across 12\ncomparisons. I resampled whole systems. Each system carries equal weight. Origins span 2017–21, outcomes 2020–24.',8.5,grey)
fig.savefig(D/'enrolment.pdf',metadata={'CreationDate':None,'ModDate':None,'Title':'Why did upper-secondary enrolment look flat?'})
fig.savefig(D/'enrolment.png',dpi=200)
fig.savefig('/tmp/mm-compare-review.png',dpi=104)
