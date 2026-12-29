"""Produce the country table and the upper-secondary diagnostic, using only changes.csv."""
from pathlib import Path
from decimal import Decimal, ROUND_HALF_UP
import matplotlib as mpl
mpl.use('Agg')
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from matplotlib.lines import Line2D

HERE=Path(__file__).resolve().parent
mpl.rcParams.update({'pdf.fonttype':42,'font.family':'DejaVu Sans','font.size':10,'axes.unicode_minus':True})
navy='#17384A'
muted='#465F6C'
rust='#993F1D'
teal='#086960'
light='#DAE4E8'
def signed(x):
    rounded=Decimal(str(x)).quantize(Decimal('0.01'),rounding=ROUND_HALF_UP)
    return f'{rounded:+.2f}'.replace('-','−')
x=pd.read_csv(HERE/'changes.csv')
stages=['primary','secondary','higher']
lines=['# Where the two measures agree and disagree','',
       'For each stage, the first number gives the change in the richer minus poorer rate in percentage points. A positive value means the gap widened. The second number divides the final richer-to-poorer odds ratio by its initial value. A value below 1 means the relative odds advantage fell. A dash marks a zero in the initial poorer group. Bold entries combine a wider point gap with a lower odds ratio.','',
       '| Country | Surveys | Primary | Upper secondary | Higher education |','|---|---:|---:|---:|---:|']
for (name,s,e),g in x.groupby(['country','start','end']):
    def cell(r):
        value=f'{r.factor:.3f}×' if r.interior else '—'
        txt=f'{signed(r.absolute_pp)} / {value}'
        return '**'+txt+'**' if r.absolute_pp>0 and r.factor<1 else txt
    items=[cell(r) for r in g.set_index('stage').loc[stages].itertuples()]
    lines.append(f'| {name} | {s}–{e} | '+' | '.join(items)+' |')
lines.extend(['','Primary completion covers ages 15–24, upper-secondary completion ages 20–29 and two years of higher education ages 25–29. [Methods](README.md) and [unrounded changes](changes.csv) give the definitions and source details.'])
(HERE/'countries.md').write_text('\n'.join(lines)+'\n')

a=x[(x.stage=='secondary') & x.interior].sort_values('bottom0')
assert len(a)==32
def text(x,y,s,size=10,c=navy,w='normal',ha='left'):
    fig.text(x,y,s,ha=ha,va='center',fontsize=size,color=c,fontweight=w)
def line(x,x2,y,y2,c=light,w=.7):
    fig.add_artist(Line2D([x,x2],[y,y2],color=c,linewidth=w,transform=fig.transFigure))
def dot(x,y,emphasis,col):
    fig.add_artist(Line2D([x],[y],marker='o' if emphasis else 'D',ms=5.4 if emphasis else 4.4,
                        color=col,lw=0,transform=fig.transFigure))
fig=plt.figure(figsize=(11,13),facecolor='white')
text(.047,.965,'Who finished upper secondary?',21,navy,'bold')
text(.048,.931,'In 19 countries the richer group gained more percentage points, yet its advantage in the odds of finishing fell.',11)
text(.048,.912,'In each of the 19, fewer than 5% of the poorer group had finished when the comparison began.',11)
dot(.055,.882,True,rust)
text(.068,.882,'Point gap widened and odds ratio fell',9.8,rust,'bold')
dot(.382,.882,False,muted)
text(.397,.882,'Other combinations',9.8,muted,'bold')
text(.95,.882,'DHS estimates for ages 20–29',9.8,muted,'normal','right')
line(.047,.953,.866,.866)
text(.047,.842,'Country',10,navy,'bold')
text(.259,.847,'Poorer group',9.7,navy,'bold','right')
text(.259,.831,'at the start',9.7,navy,'bold','right')
text(.452,.847,'Change in the point gap',10,navy,'bold','center')
text(.452,.831,'Percentage points',9.4,muted,'normal','center')
text(.792,.847,'Final odds ratio ÷ initial odds ratio',10,navy,'bold','center')
text(.792,.831,'Below 1 means a smaller relative advantage',9.4,muted,'normal','center')
def X(v):
    return .305+(v+20)/55*.253
def Y(v):
    return .653+(np.log2(v)+4)/5.4*.235
for pos,ticks in [(X,[-20,-10,0,10,20,30]), (Y,[.0625,.125,.25,.5,1,2])]:
    for k in ticks:
        label=str(k).replace('-','−') if pos==X else {1:'1',2:'2',.5:'½',.25:'¼',.125:'⅛',.0625:'1/16'}[k]
        text(pos(k),.806,label,9,muted,'normal','center')
y=.78
step=.0192
for desc,g in [('Below 1%',a[a.bottom0<1]),('1% to under 5%',a[(a.bottom0>=1)&(a.bottom0<5)]),('5% or more',a[a.bottom0>=5])]:
    select=(g.absolute_pp>0)&(g.factor<1)
    text(.047,y,f'{desc} at the start',10,teal,'bold')
    text(.952,y,f'{select.sum()} of {len(g)} countries',9.7,teal,'bold','right')
    line(.28,.806,y,y)
    y-=step*1.23
    for pos,ticks in [(X,[-20,-10,0,10,20,30]),(Y,[.0625,.125,.25,.5,1,2])]:
        for k in ticks:
            central=(pos==X and k==0) or (pos==Y and k==1)
            line(pos(k),pos(k),y+step*.42,y-step*(len(g)-.52),'#748E98' if central else '#E2E8EB',1 if central else .6)
    for r in g.itertuples():
        hi=r.absolute_pp>0 and r.factor<1
        col=rust if hi else muted
        wt='bold' if r.iso3 in ('NPL','JOR') else 'normal'
        text(.047,y,r.country,9.3,navy,wt)
        text(.259,y,f'{r.bottom0:.3f}%',9.2,muted,'normal','right')
        for pos,base,v in [(X,0,r.absolute_pp),(Y,1,r.factor)]:
            line(pos(base),pos(v),y,y,'#E3AE98' if hi else '#A8B8BF',1.45)
            dot(pos(v),y,hi,col)
        text(.608,y,signed(r.absolute_pp),9.3,col,wt,'right')
        text(.952,y,f'{r.factor:.3f}×',9.3,col,wt,'right')
        y-=step
    y-=step*.3
line(.047,.953,y+.003,y+.003)
text(.048,y-.014,'Each country compares its first and last eligible surveys. The poorer rate averages asset quintiles 1 and 2. The richer rate averages',9.5,muted)
text(.048,y-.031,'quintiles 4 and 5. The gap subtracts the poorer rate from the richer rate. The right axis uses a log scale. Niger had a zero starting',9.5,muted)
text(.048,y-.048,'rate for the poorer group, so its odds ratio has no finite starting value. UNESCO WIDE, April 2026, DHS surveys.',9.5,muted)
assert .033<y<.1
fig.savefig(HERE/'advantage.pdf',metadata={'CreationDate':None,'ModDate':None})
fig.savefig(HERE/'advantage.png',dpi=200)
