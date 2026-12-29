from pathlib import Path
"""Draw the two figures in the research note from disclosed group statistics."""
import matplotlib as mpl
mpl.use('Agg')
import matplotlib.pyplot as plt
import numpy as np, pandas as pd
from matplotlib import font_manager
fonts={f.name for f in font_manager.fontManager.ttflist}
ink,navy,teal,orange,grey,light='#152F42','#205884','#006E60','#A34520','#4D6473','#D4E0E6'
mpl.rcParams.update({'font.family':'Arial' if 'Arial' in fonts else 'DejaVu Sans','font.size':9.6,'text.color':ink,
                     'pdf.fonttype':42,'svg.fonttype':'none','svg.hashsalt':'motor29','axes.axisbelow':True})
def canvas(h,ylim):
    fig=plt.figure(figsize=(6.3,h))
    ax=fig.add_axes([0,0,1,1]);ax.set(xlim=(0,100),ylim=ylim);ax.axis('off')
    return fig,ax
def say(x,y,s,color=ink,weight='normal',ha='left',size=9.5):
    ax.text(x,y,str(s),ha=ha,va='center',color=color,weight=weight,fontsize=size)
def draw(x,low,high,y,c,mark='o'):
    ax.plot([low,high],[y,y],lw=1.7,color=c,solid_capstyle='round')
    ax.scatter([x],[y],color=c,marker=mark,s=26,zorder=3,edgecolor='white',lw=.7)
def save(name,desc):
    fig.savefig(name+'.pdf',metadata={'CreationDate':None,'Subject':desc})
    fig.savefig(name+'.svg',metadata={'Date':None,'Description':desc})
    svg=Path(name+'.svg')
    svg.write_text('\n'.join(line.rstrip() for line in svg.read_text().splitlines())+'\n')
    plt.close(fig)
g=pd.read_csv('comparison.csv')
g=g[(g.gap==1)&(g.years==3)&~g.unflagged].set_index(['stage','outcome'])
fig,ax=canvas(2.94,(-.82,10.5))
f=lambda r:79+92*r
for x,label in [(0.6,'Measure'),(37,'Systems'),(47,'Narrower'),(58,'Wider'),(79,'Difference in points')]:
    say(x,10,label,grey,'bold','left' if x<1 else 'center',8.6)
for v in [-.2,-.1,0,.1,.2]:
    ax.plot([f(v)]*2,[-.01,9.5],color=grey if v==0 else light,lw=.8 if v==0 else .5,zorder=-1)
    say(f(v),-.45,'0' if not v else f'{100*v:+.0f}'.replace('-','−'),grey,ha='center',size=8.7)
for i,(k,name) in enumerate([('3','Upper secondary'),('5T8','Tertiary')]):
    y=9.1-i*5
    say(.6,y,name,teal,'bold')
    for j,(m,label) in enumerate([('private','Private enrolment'),('public','Public enrolment'),('combined','Both sectors together'),('purchases','Household purchases')]):
        a=g.loc[(k,m)]; yy=y-.9*(1+j)
        c=orange if m=='purchases' else navy
        say(.6,yy,label,c)
        say(37,yy,int(a.systems),grey,ha='center')
        for x,v in [(47,a.rising_narrow),(58,a.rising_widen)]:
            say(x,yy,f'{v:.1%}',ha='center')
        draw(f(a.rising_difference),f(a.rising_lo),f(a.rising_hi),yy,c,'D' if m=='purchases' else 'o')
save('pay','Private gross enrolment rose in 64.0% versus 61.3% of upper-secondary windows and 74.5% versus 72.9% of tertiary windows. All eight differences have intervals spanning zero.')
fig,ax=canvas(2.34,(-.85,8.05))
d=pd.read_csv('ph/floor.csv').set_index(['age','measure','group'])
f=lambda x:57+1.36*x
for x,label in [(.6,'Last grade completed'),(36,'Bottom two'),(48,'Upper three'),(77.4,'Gap in percentage points')]:
    say(x,7.56,label,grey,'bold','left' if x<1 else 'center',8.6)
for v in [0,10,20,30]:
    ax.plot([f(v)]*2,[-.01,7.0],color=grey if v==0 else light,lw=.8 if v==0 else .5,zorder=-1)
    say(f(v),-.46,v,grey,ha='center',size=8.7)
for i,age in enumerate(['18-20','21-22']):
    y=6.63-i*3.65
    say(.6,y,'Ages '+age.replace('-','–'),teal,'bold')
    for j,(m,label) in enumerate([('below_grade_10','Below Grade 10'),('grade_10_or_11_last','Grade 10 or 11'),('named_grades','Total below diploma')]):
        yy=y-.91*(1+j);c=[navy,orange,ink][j]
        say(.6,yy,label,c,weight='bold' if j==2 else 'normal')
        for x,q in [(36,'Q12'),(48,'Q345')]:
            say(x,yy,f'{d.loc[(age,m,q)].pct:.1f}%',ha='center')
        a=d.loc[(age,m,'Q12_minus_Q345')]
        draw(f(a.pct),f(a.lo),f(a.hi),yy,c,'D' if j==2 else 'o')
save('floor','In 2022, nonattendance without a secondary qualification among 18–20-year-olds was 23.6% in the bottom two wealth quintiles versus 9.3% in the upper three. 12.8 of the 14.3 points came from below Grade 10. The corresponding gap at 21–22 was 25.1 points, with 22.5 from below Grade 10.')
