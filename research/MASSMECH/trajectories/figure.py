"""One-page comparison for all observations or only those in matched pairs."""
import sys,pandas as pd
matched="--matched" in sys.argv
from common import D, ST, windows
import matplotlib as mpl
mpl.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle
from matplotlib.lines import Line2D
import numpy as np

mpl.rcParams.update({'font.family':'DejaVu Sans','pdf.fonttype':42,'font.size':10})
q=windows()
if matched:
    ids=pd.read_csv(D/'results/pairs_support.csv')
    ix=['stage','year','code']
    q=q.merge(ids[ids.kind.eq('main')&ids.matched][ix],on=ix,validate='1:1')
labels=['Primary','Lower secondary','Upper secondary','Tertiary']
states=['up','flat','down']
groups=[q[q.prior==k] for k in states]
rebound=q[q.prior.eq('down')&q.outcome.eq('up')]
n_recovered=int(rebound.regained.sum())
W,H=648,794
fig=plt.figure(figsize=(W/72,H/72),facecolor='white',dpi=144)
ink='#152f45'; teal='#006b64'; rust='#a34b2b'; slate='#496275'
grey='#d4dfdf'; track='#e5eeee'
l,r=34,614
def t(x,y,v,size=10,c=ink,b=False,ha='left'):
    fig.text(x/W,1-y/H,v,fontsize=size,color=c,weight='bold' if b else 'normal',ha=ha,va='center')
def line(x,z,y,c=grey,w=.8):
    fig.add_artist(Line2D((x/W,z/W),(1-y/H,1-y/H),transform=fig.transFigure,color=c,lw=w))
def rect(x,y,w,h,c):
    fig.add_artist(Rectangle((x/W,1-(y+h/2)/H),w/W,h/H,transform=fig.transFigure,ec='none',facecolor=c))
def bar(x,y,w,p,c):
    assert 0<=p<=1
    rect(x,y,w,7,track)
    rect(x,y,w*p,7,c)
    rect(x+w/2,y,.75,10,'#879a9f' if p<.5 else '#ffffff')

t(l,27,'MASSMECH     /     IN SEARCH OF THE SURPLUS MOTOR',9,teal,True)
t(r,27,'MATCHED SYSTEMS' if matched else 'BEFORE MATCHING',9,teal,True,'right')
t(l,60,'How often did the enrolment ratio keep rising?',20.5,ink,True)
ps=[(groups[0].query('stage==@s').outcome=='up').mean() for s in ST]
if matched:
    t(l,88,'I paired systems at the same level and date with similar income and enrolment and the same earlier',10.9)
    t(l,104,'direction. These percentages count both members of each pair, including pairs that moved together.',10.9)
else:
    t(l,88,f'After a rise in the gross enrolment ratio, a further rise followed in {ps[0]:.1%} of primary comparisons and',11)
    t(l,104,f'{ps[-1]:.1%} of tertiary comparisons. Each comparison follows one education system at one level.',11)
line(l,r,124)
t(l,146,'A    What happened in the next three years?',13,ink,True)
t(l,168,'I counted a rise or fall of at least three percentage points over three years. Smaller changes in either',10,slate)
t(l,182,'direction count as little change. The three percentages in each row share the same denominator.',10,slate)
t(l,207,'Level',9.5,slate,True)
t(208,207,'Periods',9.5,slate,True,'right')
palette=[teal,slate,rust]
xx=[232,365,498]
for x,lab,c in zip(xx,['Rose','Changed little','Fell'],palette):
    t(x,207,lab,9.5,c,True)
line(l,r,218)
total=0
for j,(group,title) in enumerate(zip(groups,['After a rise','After little change','After a fall'])):
    top=234+j*106
    t(l,top,title,10.5,ink,True)
    for i,(s,label) in enumerate(zip(ST,labels)):
        y=top+20+i*19
        frame=group[group.stage.eq(s)]
        n=len(frame)
        total+=n
        t(l+10,y,label,10.25)
        t(208,y,f'{n:,}',10.25,slate,False,'right')
        shares=[frame.outcome.eq(k).mean() for k in states]
        assert np.isclose(sum(shares),1)
        for p,x,c in zip(shares,xx,palette):
            bar(x,y,72,p,c)
            t(x+116,y,f'{p:.1%}',10.25,ink,False,'right')
    line(l,r,top+91)
assert total==len(q)
t(l,561,'B    How often did a rebound make up the earlier loss?',13,ink,True)
t(l,583,f'In {len(rebound)} comparisons a rise followed a fall. In {n_recovered} of these, the ratio finished at or above its level',10,slate)
t(l,597,'at the start of the earlier period. The denominator at each level includes every rebound.',10,slate)
for x,lab,ha in [(l,'Level','left'),(307,'Recovered / rebounds','right'),(334,'Share that recovered','left')]:
    t(x,620,lab,9.5,slate,True,ha)
for i,(s,label) in enumerate(zip(ST,labels)):
    y=640+i*18.5
    a=rebound.loc[rebound.stage.eq(s),'regained']
    p=a.mean()
    t(l+10,y,label,10.25)
    t(307,y,f'{a.sum()} / {len(a)}',10.25,ink,False,'right')
    bar(334,y,225,p,ink)
    t(r,y,f'{p:.1%}',10.25,ink,False,'right')
line(l,r,712)
if matched:
    t(l,728,f'The {len(q)//2:,} pairs include {q.code.nunique()} systems. At the starting date, incomes per person differ by at most 30% and enrolment',9.1,slate)
    t(l,741,'ratios by at most 7.5 points. For each start year t in 2002–21, I compared t−4 to t−1 with t to t+3. The ratio counts',9.1,slate)
    t(l,754,'pupils per 100 people of official age. Windows overlap. The bars run from zero to 100%, with a mark at 50%.',9.1,slate)
else:
    t(l,728,f'I used all {len(q):,} eligible comparisons in {q.code.nunique()} systems. For each start year t from 2002 to 2021, I compared the',9.1,slate)
    t(l,741,'change from t−4 to t−1 with the change from t to t+3. The ratio counts all pupils per 100 people of official age',9.1,slate)
    t(l,754,'for that level. Periods overlap and systems recur. Every bar runs from 0 to 100% with a tick at 50%.',9.1,slate)
t(l,773,'UNESCO Institute for Statistics, OPRI, February 2026. Eligibility requires income at the start and ratios at all four dates.',8.6,slate)
# Check that each text object fits on the exported page and that no two labels collide.
fig.canvas.draw()
boxes=[(a.get_text(),a.get_window_extent(fig.canvas.get_renderer())) for a in fig.texts]
for i,(name,box) in enumerate(boxes):
    assert min(box.x0,box.y0,fig.bbox.x1-box.x1,fig.bbox.y1-box.y1)>2,name
    for other,b in boxes[:i]:
        assert not box.overlaps(b),(name,other)
name='matched' if matched else 'transitions'
fig.savefig(D/(name+'.pdf'),metadata={'Title':'How often did the enrolment ratio keep rising?','CreationDate':None,'ModDate':None})
fig.savefig(D/(name+'.png'),dpi=220)
plt.close(fig)
