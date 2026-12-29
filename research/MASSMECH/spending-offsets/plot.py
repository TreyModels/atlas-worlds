"""Build the comparison figure from the two matched OECD spending tables."""
from pathlib import Path
import matplotlib as mpl
mpl.use('Agg')
import matplotlib.pyplot as plt
import pandas as pd
from matplotlib.patches import Rectangle
from matplotlib.lines import Line2D
D=Path(__file__).resolve().parent
mpl.rcParams.update({'font.family':'DejaVu Sans','pdf.fonttype':42,'ps.fonttype':42})
ink='#172F46'; slate='#425C6E'; rust='#9D451B'; teal='#006C69'; light='#DFE7EB'; tan='#E5C094'
fig=plt.figure(figsize=(9.25,9.3),facecolor='white')
def text(x,y,s,size=10,color=ink,bold=False,align='left',**kw):
    fig.text(x,y,s,fontsize=size,color=color,fontweight='bold' if bold else 'normal',ha=align,va='center',**kw)
def rule(y):
    fig.add_artist(Line2D([.046,.957],[y,y],color=light,lw=.8))
def rect(x,y,w,h,c):
    fig.add_artist(Rectangle((x,y-h/2),w,h,facecolor=c,edgecolor='none',transform=fig.transFigure))
def fmt(n,dec=2):
    return f'{n:+.{dec}f}'.replace('-','−')
z=pd.read_csv(D/'balanced_accounts.csv')
z=z[z.measure.eq('oecd')]
v=z[z['sample'].eq('same_dates')].set_index(['code','stage'])
p=z[z['sample'].eq('panel')]
assert len(v)==6 and len(p)==73*3 and p.code.nunique()==16
text(.046,.966,'Did households make up the public spending cut?',17,ink,True)
text(.046,.928,'Direct payments to educational institutions, in constant 2015 PPP dollars per resident',10.4,slate)
rule(.903)
text(.046,.868,'A    Two countries from the original secondary comparison',12,ink,True)
text(.046,.834,'The first two figures show how much each payer added or withdrew. The last column includes all sources.',9.6,slate)
text(.046,.789,'School level',9,slate,True)
text(.416,.789,'Government',9,ink,True,'right')
text(.593,.789,'Households',9,rust,True,'right')
text(.775,.789,'Combined',9,teal,True,'right')
text(.954,.789,'All sources',9,slate,True,'right')
stages=['primary','secondary','tertiary']
for j,(code,country) in enumerate([('AUT','Austria'),('EST','Estonia')]):
    y=.75-j*.166
    r=v.loc[(code,'primary')]
    rect(.046,y,.91,.033,'#EFF3F5')
    text(.055,y,f'{country}    {r.start}–{r.end}',10,ink,True)
    for i,s in enumerate(stages):
        yy=y-.042-i*.037
        r=v.loc[(code,s)]
        text(.055,yy,s.title(),10.2,ink,i==1)
        for x,c,f in zip([.416,.593,.775,.954],[ink,rust,teal,slate],['dg','dh','dsub','totalgrowth']):
            value=fmt(r[f])+'%' if f=='totalgrowth' else fmt(r[f])
            text(x,yy,value,10.3,c,i==1,'right')
rule(.439)
text(.046,.405,'B    What happened when public payments fell?',12,ink,True)
text(.046,.373,'Each row draws on the same 73 three-year intervals in 16 countries. The bars include only cuts at that level.',9.4,slate)
for x,c,label in [(.046,light,'Household payments flat or down'),(.437,tan,'Covered part'),(.623,teal,'Covered the full cut')]:
    rect(x,.331,.019,.017,c);text(x+.028,.331,label,9.2)
text(.046,.288,'School level',9,slate,True)
text(.49,.288,'Share of cuts by outcome (counts shown)',9,slate,True,'center')
text(.954,.288,'All sources rose',9,slate,True,'right')
for i,s in enumerate(stages):
    y=.247-.048*i
    q=p[p.stage.eq(s)&p.dg.lt(0)]
    text(.046,y,s.title(),10,ink,True)
    x=.211
    for kind,c in [('none',light),('partial',tan),('full',teal)]:
        n=q.status.eq(kind).sum()
        w=.554*n/len(q)
        rect(x,y,w,.035,c)
        text(x+w/2,y,str(n),9.3,'white' if kind=='full' else ink,True,'center')
        x+=w
    text(.954,y,f'{q.dtotal.gt(0).sum()} of {len(q)}',10,slate,True,'right')
rule(.119)
text(.046,.095,'OECD education finance accounts, release 1.0. Intervals overlap. Austria’s +0.07 is sensitive to rounding.',8.6,slate)
text(.046,.071,'Payments by households can include grants. The OECD reports the all-source total separately. Some component',8.6,slate)
text(.046,.047,'sums differ from that total. The data measure amounts paid and cannot establish why the payments changed.',8.6,slate)
fig.savefig(D/'offsets.png',dpi=195)
fig.savefig(D/'offsets.pdf',metadata={'CreationDate':None,'ModDate':None,'Author':'Dr. Trey Menefee'})
