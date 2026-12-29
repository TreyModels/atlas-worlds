from models import *
import matplotlib as mpl
mpl.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.lines import Line2D
mpl.rcParams.update({'font.family':'DejaVu Sans','pdf.fonttype':42,'font.size':9,'axes.spines.top':False,'axes.spines.right':False,'axes.spines.left':False,'axes.spines.bottom':False})
ink='#172f46'; teal='#00685f';rust='#b14923';muted='#486072';light='#d1dee2'
fig=plt.figure(figsize=(8.5,10.5),facecolor='white')
def tx(y,s,size=10,x=.065,col=ink,bold=False,ha='left'):
    fig.text(x,y,s,va='top',ha=ha,fontsize=size,color=col,weight='bold' if bold else 'normal')
def rule(y):fig.add_artist(Line2D([.065,.935],[y,y],transform=fig.transFigure,lw=.85,color=light))
def fmt(x,n=2):
    return (f'{x:+.{n}f}' if abs(x)>.5*10**-n else f'{0:.{n}f}').replace('-','−')
tx(.959,'MASSMECH     /     IN SEARCH OF THE SURPLUS MOTOR',9,col=teal,bold=True)
tx(.959,'29 DECEMBER 2026',9,.935,teal,True,'right')
tx(.926,'Do school systems follow their neighbours?',20,bold=True)
tx(.883,'The timing of changes in compulsory schooling clustered along borders. Earlier enrolment\ngrowth elsewhere in the region added little to forecasts of changes in enrolment ratios.',10.7)
rule(.835)
tx(.82,'A    What counted as a match in the earlier comparison?',13,bold=True)
tx(.791,'I compared 95 overlapping group averages with a range around each prediction. A forecast could\nfall inside that range and still point in the wrong direction.',9.8,col=muted)
p=pd.read_csv(R/'old_scores.csv').query("outcome=='all'").set_index('model')
for label,x in [('Within range',.675),('Correct direction',.921)]:tx(.739,label,9.5,x,muted,True,'right')
for k,(name,label) in enumerate([('flat','No change'),('development','Development and earlier schooling'),('diffusion','Development plus regional enrolment trends')]):
    row=p.loc[name];y=.714-k*.024
    tx(y,label,10,.081);tx(y,str(row.pass_count),10,.675,ink,True,'right')
    tx(y,str(row.sign_count) if name!='flat' else 'No direction predicted',9.5,.921,muted,False,'right')
rule(.633)
tx(.619,'B    Did earlier enrolment growth in the region help predict growth here?',12,bold=True)
tx(.591,'Reduction in average absolute forecast error, in percentage points. Values above zero favour adding\nthe regional trend. Lines show approximate 95% simultaneous intervals across nine comparisons.',9.6,col=muted)
p=pd.read_csv(R/'gain.csv').query("sample=='main' and omit=='none' and reference=='rich'").set_index('stage')
a=fig.add_axes([.34,.423,.498,.104])
a.axvline(0,lw=1,c=muted);a.set_xlim(-.055,.075);a.set_ylim(-.5,2.5)
for i,s in enumerate(S):
    r=p.loc[s];y=2-i
    a.plot([r.low,r.high],[y,y],c=teal,lw=2)
    a.scatter([r.gain],[y],s=52,color=teal,ec='white',zorder=4)
    a.text(.096,y,fmt(r.gain,3),ha='right',va='center',weight='bold',color=ink)
a.set_xticks([-.04,-.02,0,.02,.04,.06],['−0.04','−0.02','0','+0.02','+0.04','+0.06'])
a.set_yticks([2,1,0],['Primary  ·  58 systems','Upper secondary  ·  44','Tertiary  ·  42'],color=ink)
a.tick_params(length=0,pad=5,labelsize=9);a.tick_params(axis='x',labelcolor=muted)
tx(.389,'I compared similar systems inside and outside the region. Each system received equal weight.\nThe 565 forecasts start in 2017–21 and cover three years. I resampled whole systems.',9.2,col=muted)
rule(.344)
tx(.331,'C    When one country extended compulsory schooling, did a neighbour follow?',11.45,bold=True)
tx(.302,'Change in the annual probability of an extension, in percentage points, for a 10-point increase in the\nshare of neighbours that extended compulsory schooling earlier. Dots show estimates using actual borders.',9.5,col=muted)
z=pd.read_csv(R/'lag_check.csv');b=pd.read_csv(R/'lag_draws.csv')
a=fig.add_axes([.34,.109,.498,.134]);a.axvline(0,c=muted,lw=.85)
for j,r in z.iterrows():
    y=4-j
    l,h=b[r.window].quantile([.025,.975]);a.plot([l,h],[y,y],lw=5,color='#afc3cf',solid_capstyle='round')
    a.scatter(r.points_per_10pp,y,c=rust,ec='white',s=53,zorder=3)
    a.text(1.1,y,fmt(r.points_per_10pp),color=ink,ha='right',va='center',weight='bold')
a.set_xlim(-.59,.87);a.set_ylim(-.6,4.6)
a.set_xticks([-.4,-.2,0,.2,.4,.6,.8],['−0.4','−0.2','0','+0.2','+0.4','+0.6','+0.8'])
a.set_yticks([4,3,2,1,0],[s+' years earlier' for s in z.window],color=ink)
a.tick_params(length=0,pad=5,labelsize=9);a.tick_params(axis='x',labelcolor=muted)
tx(.074,'The bars span the middle 95% of 1,999 reshuffled border networks within region and initial income groups.\nThis follow-up holds the years fixed at 2006–24 across 113 systems and 59 reported extensions. National\nreporting dates can differ from enactment dates. Sources include UIS, World Development Indicators and CEPII.',8.6,col=muted)
fig.savefig(D/'regional.pdf',metadata={'CreationDate':None,'ModDate':None})
fig.savefig(D/'regional.png',dpi=210)
