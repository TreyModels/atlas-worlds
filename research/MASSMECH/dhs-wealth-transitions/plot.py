"""Draw the exploratory WIDE comparison using only published aggregates."""
from pathlib import Path
import matplotlib as mpl
mpl.use('Agg')
from matplotlib import pyplot as plt
import pandas as pd

ROOT=Path(__file__).resolve().parent
mpl.rcParams.update({'pdf.fonttype':42,'font.family':'DejaVu Sans','font.size':10})
navy='#142F42'
teal='#086D68'
rust='#A43D17'
muted='#485F6E'
grid='#DAE3E7'
data=pd.read_csv(ROOT/'nesting_by_country.csv').query("check=='all_three'").copy()
assert data.iso3.nunique()==len(data)==33 and not data.iso3.eq('PHL').any()
data['country']=data.country.replace({'D. R. Congo':'DR Congo','U. R. Tanzania':'Tanzania','Dominican Rep.':'Dominican Rep.'})
data.loc[data.iso3=='CIV','country']='Côte d’Ivoire'
data=data.sort_values(['directions','country'])
groups=[('NNN','Narrower at all three levels'),('NNW','Narrower at primary and upper secondary'),
        ('NWW','Narrower at primary only'),('WWW','Wider at all three levels')]
assert set(data.directions)=={k for k,label in groups}
fig=plt.figure(figsize=(11,14.6),facecolor='white')
ax=fig.add_axes((0,0,1,1))
ax.set_xlim(0,110);ax.set_ylim(146,0);ax.axis('off')

def line(x1,x2,y1,y2,c=grid,lw=.6):
    ax.plot([x1,x2],[y1,y2],lw=lw,color=c,solid_capstyle='round',clip_on=False,zorder=1)

def txt(x,y,t,sz=10,c=navy,w='normal',ha='left'):
    return ax.text(x,y,t,fontsize=sz,ha=ha,va='center',weight=w,color=c,zorder=4)

txt(3.8,4.7,'Where did the schooling gap between rich and poor narrow?',18,navy,'bold')
txt(3.8,8.5,'Change in the gap between the top and bottom two asset quintiles, in percentage points',12,muted)
txt(3.8,12.1,'In each of the six countries where the upper-secondary gap narrowed, the primary gap also narrowed.',10.8)
ax.scatter(4.3,15.5,s=32,marker='s',c=teal)
txt(5.7,15.5,'Gap narrowed',10.5,teal,'bold')
ax.scatter(22.3,15.5,s=34,marker='o',c=rust)
txt(23.7,15.5,'Gap widened',10.5,rust,'bold')
txt(106,15.5,'33 countries   /   First and last surveys covering all three levels',10,muted,ha='right')
line(3.8,106,18.0,18.0,navy,.85)
txt(3.8,21.0,'Country',10.5,navy,'bold')
txt(27.3,21.0,'Years',10.5,navy,'bold','right')
plots=[(30.5,'Primary','Completed, ages 15–24','primary_change'),
       (56.5,'Upper secondary','Completed, ages 20–29','middle_change'),
       (82.5,'Higher education','Two years, ages 25–29','higher_change')]
def xpos(base,x): return base+(x+40)*.216
for base,label,sub,key in plots:
    txt(base,20.95,label,11.3,navy,'bold')
    txt(base,23.35,sub,9.4,muted)
    for x in [-40,-20,0,20,40]:
        txt(xpos(base,x),26.25,('+' if x>0 else '')+str(x).replace('-','−'),8.5,muted,ha='center')
y=29.25
for rank,(code,title) in enumerate(groups):
    subset=data[data.directions==code]
    ax.add_patch(plt.Rectangle((3.8,y-1.32),102.2,2.7,color='#EAF0F2',lw=0))
    txt(4.55,y,f'{title}  ({len(subset)})',10,navy,'bold')
    y+=2.91
    for base,label,sub,key in plots:
        line(xpos(base,0),xpos(base,0),y-1.32,y+2.53*(len(subset)-1)+1.23,'#A8BAC3',.75)
    for ix,r in enumerate(subset.itertuples()):
        txt(4.45,y,r.country,10)
        txt(27.3,y,f'{r.start}–{r.end}',9.5,muted,ha='right')
        if ix<len(subset)-1:line(3.8,106,y+1.27,y+1.27,'#E5EAEC',.48)
        for base,label,sub,key in plots:
            change=getattr(r,key)
            c,m=(teal,'s') if change<0 else (rust,'o')
            x=xpos(base,change)
            line(xpos(base,0),x,y,y,c,1.4)
            ax.scatter(x,y,c=c,marker=m,s=22,edgecolor=c,linewidth=.45,zorder=3)
            txt(base+23.1,y,f'{change:+.1f}'.replace('-','−'),9.75,c,'normal','right')
        y+=2.53
    y+=.66
assert y<130
line(3.8,106,y,y,navy,.78)
for i,s in enumerate([
    'Each gap subtracts the mean of the two poorest quintile rates from the mean of the two richest. Both groups can gain',
    'even as the gap widens. The three age bands describe different people. They do not track one cohort through school.',
    'The ordering shown here emerged after inspection. It broke in 5 of 60 intervals between consecutive surveys.',
    'Source: UNESCO WIDE, April 2026, DHS surveys only. The Philippines is excluded. The published rates do not supply',
    'the survey variances and covariances needed to judge uncertainty in each change.']):
    txt(3.8,y+2.45+i*2.47,s,9.75,muted)
fig.canvas.draw()
box=fig.bbox
for artist in ax.texts:
    b=artist.get_window_extent()
    assert b.x0>0 and b.x1<box.x1 and b.y0>0 and b.y1<box.y1,artist.get_text()
fig.savefig(ROOT/'wealth-transitions.pdf',metadata={'CreationDate':None,'ModDate':None})
fig.savefig(ROOT/'wealth-transitions.png',dpi=210)
