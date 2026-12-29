"""Eleven Eurostat paths with common pre-decline scaling and labelled calendar dates."""
from pathlib import Path
import matplotlib as mpl
mpl.use('Agg')
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from matplotlib.lines import Line2D
HERE=Path(__file__).resolve().parent
mpl.rcParams.update({'pdf.fonttype':42,'font.family':'DejaVu Sans','font.size':10,'axes.unicode_minus':True})
navy='#17384A';muted='#415F71';rust='#9F3B18';teal='#006961';light='#D5E0E4'
names=dict(AUT='Austria',BIH='Bosnia and Herzegovina',DEU='Germany',EST='Estonia',HRV='Croatia',
           IRL='Ireland',ISL='Iceland',LTU='Lithuania',LUX='Luxembourg',SRB='Serbia',SVN='Slovenia')
a=pd.read_csv(HERE/'pay_paths.csv')
a=a[(a.stage=='secondary')&(a.outcome=='household')&a.after.notna()].sort_values('net',ascending=False)
assert set(a.code)==set(names) and sum(a.after>0)==10 and sum(a.net>0)==5 and a.still_low.sum()==6
fig=plt.figure(figsize=(12,8.5),facecolor='white')
def text(x,y,s,size=10,c=navy,w='normal',ha='left'):
    fig.text(x,y,s,fontsize=size,color=c,fontweight=w,va='center',ha=ha)
def line(x,x2,y,y2,col=light,width=.8):
    fig.add_artist(Line2D([x,x2],[y,y2],color=col,lw=width,transform=fig.transFigure))
def dot(x,y,late=False):
    fig.add_artist(Line2D([x],[y],lw=0,marker='o' if late else 'D',ms=6.5 if late else 5.7,
                  color=teal if late else rust,mfc=teal if late else 'white',mew=1.4,transform=fig.transFigure))
def X(v):
    return .33+v/250*.414
def fmt(v):return f'{v:+.1f}%'.replace('-','−')
text(.042,.95,'Did households keep spending on secondary education?',19.8,navy,'bold')
text(.043,.903,'In 10 of 11 countries, real purchases per resident rose in the three years after a sustained fall in the education pay premium.',10.9)
text(.043,.873,'In five they ended above the amount households had spent before the fall.',10.9)
dot(.05,.824)
text(.065,.824,'Year 3, after the fall',10.4,rust,'bold')
dot(.267,.824,True)
text(.281,.824,'Year 6',10.4,teal,'bold')
text(.475,.824,'Year 0 = 100 in each country',10.4,muted,'bold')
text(.951,.824,'Change in purchases',10.1,navy,'bold','right')
line(.042,.956,.801,.801)
text(.043,.777,'Country',9.7,navy,'bold')
text(.254,.777,'Years 0–6',9.7,navy,'bold','center')
text(.847,.777,'Years 3–6',9.7,navy,'bold','right')
text(.952,.777,'Years 0–6',9.7,navy,'bold','right')
for k in [0,50,100,150,200,250]:
    text(X(k),.777,str(k),9.7,navy if k==100 else muted,'bold' if k==100 else 'normal','center')
y=.739;dy=.039
for low,label in [(True,'Pay premium remained depressed throughout years 4–6'),(False,'Pay premium rose above the cutoff at least once in years 4–6')]:
    g=a[a.still_low==low]
    text(.043,y,label,10.2,navy,'bold')
    y-=dy*1.03
    for k in [0,50,100,150,200,250]:
        line(X(k),X(k),y+.018,y-dy*(len(g)-.55),'#607D8C' if k==100 else '#DDE7EA',1.15 if k==100 else .7)
    for r in g.itertuples():
        text(.043,y,names[r.code],9.85,navy)
        text(.254,y,f'{r.t}–{r.t+6}',9.4,muted,'normal','center')
        x0,x1=X(100+r.during),X(100+r.net)
        # Slight vertical displacement keeps both symbols visible for small changes.
        line(x0,x1,y+.005,y-.005,'#8099A4',1.6)
        dot(x0,y+.005);dot(x1,y-.005,True)
        for x,u in [(.847,r.after),(.952,r.net)]:
            text(x,y,fmt(u),10.1,navy if x<.9 else teal if u>0 else rust,'bold' if x>.9 else 'normal','right')
        y-=dy
    y-=dy*.16
line(.042,.956,y+.014,y+.014)
text(.043,y-.013,'Year 0 precedes the fall. In years 1–3 the earnings ratio of intermediate to basic education stayed at least five log points below',9.55,muted)
text(.043,y-.04,'its two-year baseline. The symbols use the same spending scale. The change columns use different starting years. The sample covers',9.55,muted)
text(.043,y-.067,'11 of 26 qualifying countries. Sources include ILOSTAT employee earnings and Eurostat household purchases in chain-linked volumes.',9.55,muted)
text(.043,y-.104,'Dr. Trey Menefee    ·    MASSMECH    ·    Persistence and hysteresis',9.5,navy)
assert y>.126
fig.savefig(HERE/'persistence.pdf',metadata={'CreationDate':None,'ModDate':None})
fig.savefig(HERE/'persistence.png',dpi=190)
