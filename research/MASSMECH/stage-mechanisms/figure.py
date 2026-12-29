"""Conditional forecast accuracy and paired changes after pay compression."""
from design import *
import matplotlib as mpl
mpl.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.lines import Line2D
from matplotlib.patches import Rectangle
mpl.rcParams.update({'font.family':'DejaVu Sans','pdf.fonttype':42,'font.size':9})
navy='#152f45';teal='#006b64';red='#ae4528';slate='#42596a';line='#cbd7da'
fig=plt.figure(figsize=(9,10.7),facecolor='white')
def text(x,y,s,size=10,c=navy,w=0,ha='left',va='top'):
    fig.text(x,y,s,ha=ha,va=va,fontsize=size,color=c,weight='bold' if w else 'normal')
def rule(y):
    fig.add_artist(Line2D([.055,.946],[y,y],transform=fig.transFigure,lw=.8,color=line))
def rect(x,y,w,h,c):
    fig.add_artist(Rectangle((x,y),w,h,facecolor=c,edgecolor='none',transform=fig.transFigure,zorder=-1))
text(.055,.963,'MASSMECH     /     IN SEARCH OF THE SURPLUS MOTOR',9,teal,1)
text(.946,.963,'29 DECEMBER 2026',9,teal,1,'right')
text(.055,.93,'What helped predict the next change in schooling?',19,navy,1)
text(.055,.887,'I first used national income and the history of the outcome. I then added one set of measures at a time.\nEach number shows the percentage reduction in forecast error against that starting model.',10.2)
text(.055,.827,'A    Forecasts for systems left out of estimation',12.7,navy,1)
text(.055,.799,'Positive values indicate smaller errors. An asterisk marks a difference that survived adjustment for 77 comparisons.',9,slate)
tab=read('contrasts').query("task!='counts' and reference=='base'").set_index(['task','stage','model'])
columns=[('adoption','secondary')]+[(m,s) for m in ['expansion','persistence'] for s in S]
xs=[.310,.421,.515,.609,.712,.806,.9]
for xx,s in zip([xs[0],xs[2],xs[5]],['Adoption','Change in enrolment ratio','Continued growth']):
    text(xx,.759,s,9.7,navy,1,'center')
for i,(task,stage) in enumerate(columns):
    lab='Mandate' if i==0 else {'primary':'Primary','secondary':'Upper sec.','tertiary':'Tertiary'}[stage]
    text(xs[i],.734,lab,8.4,slate,0,'center')
    text(xs[i],.715,str(int(tab.loc[(task,stage,'motor'),'systems'])),8.7,slate,0,'center')
text(.057,.715,'Systems',8.7,slate)
labs=['Demography','Economic structure','State reach','Human capital','Credential competition','Institutional momentum','International trends','Regional links','Surplus motor','All nine together']
names=['demography','structure','state','human','credential','momentum','international','local','motor','combined']
for j,(lab,m) in enumerate(zip(labs,names)):
    y=.679-j*.0272-(.009 if j==9 else 0)
    text(.057,y,lab,9.35,navy,int(j in (8,9)),'left','center')
    for i,(task,stage) in enumerate(columns):
        row=tab.loc[(task,stage,m)]
        v=row.pct_of_reference;flag=row.low>0 or row.high<0
        c=teal if v>0 else red
        alpha=min(abs(v)/6,1)*.28+.03
        bg=(1-alpha)+alpha*np.array(mpl.colors.to_rgb(c))
        rect(xs[i]-.046,y-.0135,.092,.027,bg)
        label=('%+.2f'%v).replace('-','−')+('*' if flag else '')
        text(xs[i],y,label,8.95,navy,int(flag),'center','center')
rule(.447)
text(.055,.400,'Adoption means an increase in the required years of school that lasted into the following year. Continued growth\nmeans a second three-year rise in the gross enrolment ratio. The two probability forecasts use squared error.\nChanges in enrolment use absolute error in percentage points. Comparisons run down each column.',8.9,slate)
rule(.34)
text(.055,.322,'B    Did enrolment keep rising when the pay advantage narrowed?',12.7,navy,1)
text(.055,.292,'I compared periods in the same systems after enrolment had risen. The pay advantage is the difference\nin log monthly earnings between adjacent education groups. A fall here means at least five log points.',9.4,slate)
p=read('paired_pay').query("outcome=='continued'").set_index('stage')
for x,s in zip([.406,.662,.909],['Systems','After the gap narrowed','After a stable gap']):
    text(x,.237,s,9.1,slate,1,'right')
for j,(stage,lab) in enumerate(zip(S,['Primary','Upper secondary','Tertiary'])):
    row=p.loc[stage]; y=.21-.029*j
    text(.061,y,lab,10,navy,1)
    for x,s in zip([.406,.662,.909],[str(int(row.systems)),f'{row.compression:.1%}',f'{row.stable:.1%}']):
        text(x,y,s,10.3,navy,0,'right')
text(.055,.111,'Each percentage averages the share of qualifying periods with another increase, giving equal weight to each\nsystem. All three adjusted intervals for the paired differences include zero. The pay gap can remain large after a fall.',9,slate)
rule(.063)
text(.055,.049,'Sources include UNESCO UIS, World Development Indicators, ILOSTAT and CEPII. Details and full results accompany the figure.',8.2,slate)
fig.savefig(D/'stages.pdf',metadata={'CreationDate':None,'ModDate':None})
fig.savefig(D/'stages.png',dpi=200)
