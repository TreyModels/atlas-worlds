"""Diagnostic plot and portable country table for the common logit shift."""
from pathlib import Path
import matplotlib as mpl
mpl.use('Agg')
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from matplotlib.lines import Line2D
from model import STAGES, ROOT

mpl.rcParams.update({'pdf.fonttype':42,'font.family':'DejaVu Sans','font.size':10,'axes.unicode_minus':True})
navy='#183446';muted='#455D6D';rust='#AC411E';teal='#086960';light='#DAE4E8'
p=pd.read_csv(ROOT/'predictions.csv').query("model=='logit'")
s=pd.read_csv(ROOT/'score.csv').query("stage=='all'").set_index('model')
u=pd.read_csv(ROOT/'patterns.csv').set_index('model')
assert len(p)==99 and p.hit.sum()==91 and u.loc['logit','exact']==25

def table():
    out=['# Country comparisons','',
         'Each cell gives the observed change in the wealth gap followed by the change implied by a common shift in log odds. The unit is a percentage point. A minus sign means that the gap narrowed. An asterisk flags a missed direction. The last column counts the correct directions at the three stages.','',
         '| Country | Surveys | Primary | Upper secondary | Higher education | Correct |','|---|---:|---:|---:|---:|---:|']
    def fmt(v):return f'{v:+.2f}'.replace('-','−')
    for (name,first,last),g in p.groupby(['country','start','end']):
        t=g.set_index('stage').loc[STAGES]
        cells=[fmt(r.observed)+' / '+fmt(r.predicted)+('' if r.hit else ' \\*') for r in t.itertuples()]
        out.append(f'| {name} | {first}–{last} | '+' | '.join(cells)+f' | {g.hit.sum()}/3 |')
    out.extend(['','Primary completion refers to ages 15–24, upper-secondary completion to ages 20–29 and completing at least two years of higher education to ages 25–29. The [method and limitations](README.md) apply to all rows. The [long table](predictions.csv) supplies all alternatives and the original precision.'])
    (ROOT/'countries.md').write_text('\n'.join(out)+'\n')

def text(x,y,s,sz=10,c=navy,wt='normal',ha='left'):
    return fig.text(x,y,s,va='center',ha=ha,fontsize=sz,color=c,fontweight=wt)
def line(x1,y1,x2,y2,col=light,width=.8):
    fig.add_artist(Line2D([x1,x2],[y1,y2],color=col,lw=width,transform=fig.transFigure))

table()
fig=plt.figure(figsize=(11.4,9.0),facecolor='white')
text(.051,.952,'How much of the wealth gap can saturation explain?',20,navy,'bold')
text(.052,.907,'The model got the direction right in 91 of 99 comparisons. It missed both countries where the gap in higher education narrowed.',10.8)
text(.052,.865,'Each dot represents one of 33 countries.',10,muted)
for xx,label,marker,col in [(.401,'Correct direction','o',teal),(.58,'Wrong direction','X',rust)]:
    fig.add_artist(Line2D([xx],[.865],marker=marker,ms=7,color=col,lw=0,transform=fig.transFigure))
    text(xx+.013,.865,label,9.75,col,'bold')
line(.754,.865,.78,.865,'#6B7E88',1.2)
text(.788,.865,'Perfect agreement',9.75,muted)
locs=[.065,.38,.695]
for i,(stage,title,age) in enumerate(zip(STAGES,['Primary','Upper secondary','Higher education'],
    ['Completed, ages 15–24','Completed, ages 20–29','Two years completed, ages 25–29'])):
    d=p[p.stage==stage]
    x0=locs[i]
    text(x0,.813,title,13,navy,'bold')
    text(x0,.788,age,9.5,muted)
    ax=fig.add_axes((x0,.428,.262,.332))
    for spine in ax.spines.values():spine.set_visible(False)
    ax.set_xlim(-33,44);ax.set_ylim(-33,44)
    for f in (ax.set_xticks,ax.set_yticks):f([-30,-15,0,15,30,40])
    ax.tick_params(length=0,labelsize=8.8,colors=muted,pad=5)
    ax.grid(True,color='#E4EAEB',lw=.55)
    ax.set_axisbelow(True)
    ax.plot([-33,44],[-33,44],color='#6B7E88',lw=1,zorder=0)
    ax.axhline(0,color='#9FAFB7',lw=.8)
    ax.axvline(0,color='#9FAFB7',lw=.8)
    for hit,marker,col in [(1,'o',teal),(0,'X',rust)]:
        v=d[d.hit==hit]
        ax.scatter(v.predicted,v.observed,s=33 if hit else 60,c=col,edgecolors='white',linewidths=.55,alpha=.9,marker=marker,zorder=3+int(not hit))
    for iso,xy in [{'NGA':(-26,23)},{'BGD':(-6,30),'JOR':(-27,20)},{'JOR':(-26,29),'EGY':(-25,-12),'TJK':(11,-15)}][i].items():
        r=d[d.iso3==iso].iloc[0]
        ax.annotate(r.country,(r.predicted,r.observed),xy,fontsize=8.7,color=navy,ha='left',va='center',
                    arrowprops={'arrowstyle':'-','color':'#7B8D96','lw':.75,'shrinkA':1,'shrinkB':4})
    if i==0:ax.set_ylabel('Observed change (points)',fontsize=10,color=navy)
    ax.set_xlabel('Modelled change (points)',fontsize=10,color=navy,labelpad=6)
    text(x0,.355,f'{int(d.hit.sum())} of 33 directions correct',10.3,navy,'bold')
    text(x0,.330,f'Mean absolute error   {d.error.abs().mean():.2f} points',9.6,muted)
line(.052,.303,.952,.303,navy)
text(.052,.279,'What the model knows about the end of the period',10.1,navy,'bold')
for xx,label in [(.574,'Directions correct'),(.759,'All three correct'),(.953,'Mean absolute error¹')]:
    text(xx,.279,label,9.6,navy,'bold','right')
for i,(k,label) in enumerate([('logit','Average of the two groups at each level'),('q3','Change in the middle quintile only'),
        ('loo_logit','Changes in the other 32 countries'),('fixed','No later rates, same annual increase in log odds'),('majority','Most frequent direction in the other 32 countries')]):
    y=.25-.026*i
    text(.052,y,label,9.6)
    text(.574,y,f'{int(s.loc[k,"hits"])}/99',9.6,navy,ha='right')
    text(.759,y,f'{int(u.loc[k,"exact"])}/33',9.6,navy,ha='right')
    text(.953,y,'—' if np.isnan(s.loc[k,'mae']) else f'{s.loc[k,"mae"]:.2f}',9.6,navy,ha='right')
line(.052,.129,.952,.129)
for i,t in enumerate([
    'Gap = the mean rate in the two richest asset quintiles minus the mean in the two poorest. Negative changes mean narrowing.',
    'The plots fit the same shift in log odds to both groups, separately by country and level, using their measured endpoint average.',
    '¹ Mean absolute difference between modelled and observed changes in percentage points. The final rule predicts only a direction.',
    'UNESCO WIDE, DHS surveys, April 2026 release. The same 33 countries appear in all panels. No survey variances are available.']):
    text(.052,.105-.022*i,t,9.45,muted)
fig.canvas.draw()
for item in fig.texts:
    b=item.get_window_extent()
    assert b.x0>0 and b.x1<fig.bbox.x1 and b.y0>0 and b.y1<fig.bbox.y1,item.get_text()
fig.savefig(ROOT/'saturation.pdf',metadata={'CreationDate':None,'ModDate':None})
fig.savefig(ROOT/'saturation.png',dpi=210)
