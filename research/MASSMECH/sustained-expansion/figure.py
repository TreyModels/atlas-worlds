"""Editable figure for the temporary-expansion experiment and the forecast check."""
from pathlib import Path
import os
os.environ.setdefault('MPLCONFIGDIR','/tmp/mm-expansion-plot')
os.environ['SOURCE_DATE_EPOCH']='1798545600'
import numpy as np, pandas as pd
import matplotlib as mpl
mpl.use('Agg')
from matplotlib import pyplot as plt
from matplotlib.patches import Rectangle
from matplotlib.lines import Line2D
D=Path(__file__).resolve().parent
f=pd.read_csv(D/'simulation/annual.csv.gz').query("outcome=='enrolment' and pulse=='government' and mode in ['full','none']")
assert abs(f.gap_mcse.max()-.01781)<.0001
p=pd.read_csv(D/'countries/paired.csv').query("case=='levels' and split=='country_time' and reference=='B' and challenger=='M'").set_index('stage')
s=pd.read_csv(D/'simulation/all_settings.csv.gz').query("outcome=='enrolment' and mode=='full'")
assert len(s)==324 and len(p)==3
mpl.rcParams.update({'font.family':'DejaVu Sans','font.size':10,'pdf.fonttype':42,'axes.spines.top':False,
                     'axes.spines.bottom':False,'axes.spines.left':False,'axes.spines.right':False})
ink='#142e43'; teal='#006c68'; rust='#a8401d'; grey='#485c6c'; rule='#d6dfe1'; fill='#edf4f4'
fig=plt.figure(figsize=(10,11),facecolor='white')
def tx(x,y,txt,size=10,color=ink,weight='normal',**opts):
    fig.text(x,y,txt,fontsize=size,color=color,weight=weight,ha=opts.pop('ha','left'),va='center',**opts)
def line(x,y,x2,y2,color=rule,lw=.8,ls='-'):
    fig.add_artist(Line2D([x,x2],[y,y2],transform=fig.transFigure,color=color,lw=lw,ls=ls))
labels=['Primary','Upper secondary','Tertiary']
lev=['primary','upper_secondary','tertiary']
tx(.059,.968,'MASSMECH     /     EXPANSION AFTER A TEMPORARY INCREASE IN FUNDING',9,teal,'bold')
tx(.057,.931,'What happens after the extra funding ends?',21,ink,'bold')
tx(.059,.895,'A    Simulated enrolment after four years of extra government funding',13,ink,'bold')
tx(.059,.871,'Difference from a system that received no extra funding, in percentage points',10,grey)
line(.061,.845,.092,.845,teal,2.5);tx(.102,.845,'Families, employers and government keep responding',9.5,teal)
line(.55,.845,.582,.845,rust,2.0,'--');tx(.594,.845,'Responses switched off after year 4',9.5,rust)
for j,(l,lab) in enumerate(zip(lev,labels)):
    ax=fig.add_axes([.072+.305*j,.647,.255,.148])
    ax.axvspan(0,4,color='#e9ecec',zorder=-2)
    ax.set(xlim=(0,29.6),ylim=(-.38,6.4),yticks=[0,2,4,6],xticks=[0,4,10,20,29])
    ax.tick_params(axis="y",labelleft=(j==0))
    ax.tick_params(length=0,pad=4,labelsize=9,colors=grey)
    ax.set_axisbelow(True);ax.grid(axis='y',color=rule,linewidth=.7)
    ax.axvline(4,color='#879699',lw=.75)
    ax.set_title(lab,loc='left',fontsize=11.3,weight='bold',color=ink,pad=6)
    for m,c,ls in [('full',teal,'-'),('none',rust,'--')]:
        t=f[(f.level==l)&(f['mode']==m)].sort_values('year')
        assert len(t)==29
        x=np.r_[0,t.year];y=np.r_[0,t.gap]
        start=0 if m=='full' else 4
        ax.plot(x[start:],y[start:],color=c,ls=ls,lw=2.2 if m=='full' else 1.65,clip_on=False)
        ax.scatter([29],y[-1:],s=24,c=c,marker='o' if m=='full' else 's',ec='white',lw=.6,zorder=5)
        ax.annotate(f'{y[-1]:.2f}',(29,y[-1]),xytext=(6,0),textcoords='offset points',fontsize=9,va='center',color=c,weight='bold')
    ax.set_xlabel('Year',labelpad=4,fontsize=9,color=grey)
tx(.059,.591,'The shaded years show the grant. Each curve averages 1,024 pairs in the reference setting. Each pair gets the same',9.15,grey)
tx(.059,.576,'annual shocks. Monte Carlo standard errors stay below 0.018 points. The labels give the difference in year 29.',9.15,grey)
line(.059,.554,.94,.554)
tx(.059,.529,'B    How often did enrolment grow further in the simulations?',13,ink,'bold')
tx(.059,.505,'Each cell counts the scenarios that met all four criteria, out of 27 combinations of starting rate, level and stimulus.',9.6,grey)
xs=[.343,.507,.671,.835]
for x,head in zip(xs,['Reference','Spare places','Tight public budget','Tight family budget']):
    tx(x,.475,head,9.4,ink,'bold',ha='center')
for j,(g,txt) in enumerate(zip([.5,1,1.5],['Weak responses','Middle setting','Strong responses'])):
    y=.448-.031*j;tx(.06,y,txt,10)
    for x,env in zip(xs,['reference','spare_places','tight_investment','tight_affordability']):
        a=s[(s.strength==g)&(s.environment==env)];assert len(a)==27
        n=int(a.pass1.sum())
        fig.add_artist(Rectangle((x-.08,y-.014),.16,.028,transform=fig.transFigure,fc=teal if n else fill,alpha=.20+.8*n/27 if n else 1,lw=0))
        tx(x,y,str(n),11,'white' if n>14 else ink,'bold',ha='center')
tx(.059,.35,'Average enrolment in years 25–29 had to exceed year 4. The year 4 lead had to grow by more than one point and beat',9.1,grey)
tx(.059,.335,'the change with responses off by more than one point, allowing for simulation error. These are unweighted scenarios.',9.1,grey)
line(.059,.313,.94,.313)
tx(.059,.288,'C    Did interactions improve three-year forecasts in real systems?',13,ink,'bold')
tx(.059,.264,'Change in mean absolute error against a model of past enrolment, demographics and income, in percentage points.',9.5,grey)
ax=fig.add_axes([.354,.111,.567,.121])
ax.set(xlim=(-1.3,6),ylim=(-.45,2.6),xticks=[-1,0,1,2,3,4,5,6],yticks=[])
ax.tick_params(length=0,labelsize=9,colors=grey)
ax.axvline(0,color=ink,lw=1.1);ax.set_axisbelow(True);ax.grid(axis='x',color=rule,linewidth=.6)
for j,(l,lab) in enumerate(zip(lev,labels)):
    r=p.loc[l];y=2-j
    fy=.111+.121*(y+.45)/3.05
    tx(.06,fy,lab,10.1,ink,'bold');tx(.233,fy,f'{int(r.systems)} systems',9.3,grey)
    ax.hlines(y,-r.hi_adjusted,-r.lo_adjusted,color=rust,lw=2)
    ax.scatter([-r.gain],[y],color=rust,s=52,ec='white',lw=.9,zorder=3)
    ax.text(-r.gain+.04,y+.21,f'{-r.gain:+.2f}',va='bottom',ha='center',color=rust,weight='bold',fontsize=9)
tx(.363,.242,'Less error',9,teal,'bold');tx(.921,.242,'More error',9,rust,'bold',ha='right')
tx(.059,.068,'The expanded model adds funding, pay, private enrolment, regional trends and interactions. Each system counts equally.',9.05,grey)
tx(.059,.052,'Intervals use 20,000 country resamples and a 95% familywise adjustment for six comparisons. Forecasts use 2013–21',9.05,grey)
tx(.059,.036,'origins in withheld countries. The estimates use the archive’s revised series. The comparison tests forecast accuracy.',9.05,grey)
fig.savefig(D/'after-funding.pdf',metadata={'Creator':'MASSMECH','Title':'Expansion after a temporary increase in funding'})
fig.savefig(D/'after-funding.png',dpi=195)
if __name__=='__main__' and 'PREVIEW' in os.environ:
    fig.savefig(os.environ['PREVIEW'],dpi=102)
