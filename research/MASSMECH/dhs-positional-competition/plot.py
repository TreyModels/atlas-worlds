"""Render the two subsequent comparisons and an accessible record of every country."""
from pathlib import Path
import numpy as np
import pandas as pd
import matplotlib as mpl
mpl.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.lines import Line2D
HERE=Path(__file__).resolve().parent
mpl.rcParams.update({'pdf.fonttype':42,'font.family':'DejaVu Sans','font.size':10,'axes.unicode_minus':True})
navy='#183446';muted='#425D6B';rust='#A23F1B';teal='#006961';light='#D7E2E6'
x=pd.read_csv(HERE/'cases.csv')
stats=pd.read_csv(HERE/'summary.csv')
names={'conditional':'Lower secondary among primary completers, ages 15–24',
       'lower':'Lower secondary among all, ages 15–24',
       'upper':'Upper secondary among all, ages 20–29',
       'higher':'Two years of higher education among all, ages 25–29'}
def fmt(v):return f'{v:+.2f}'.replace('-','−')
notes=['# Where did the richer group advance faster?','',
    'The first interval measures how much of the earlier advantage the poorer group closed through its own gains. Catch-up is in points per decade. The next three columns give the richer group’s rate at the start of the second interval and the expected and observed rates at its end. Each excess is the observed minus expected rate, scaled to points per decade. The last column subtracts the poorer group’s excess from the richer group’s.','',
    'Each benchmark uses all other eligible countries. A positive excess means that group passed its benchmark. [Methods and limitations](README.md) · [Full results](cases.csv)']
for key,name in names.items():
    d=x[x.route==key].sort_values(['x','country'],ascending=[False,True])
    notes.extend(['','## '+name,'','Earlier attainment is '+('upper-secondary completion at ages 20–29.' if key=='higher' else 'primary completion at ages 15–24.'),'',
                  '| Country | Survey years | Catch-up | Rich start | Rich expected | Rich observed | Rich excess | Poor excess | Difference |',
                  '|---|---|---:|---:|---:|---:|---:|---:|---:|'])
    for r in d.itertuples():
        notes.append(f'| {r.country} | {r.A} / {r.B} / {r.C} | {10*r.x:.2f} | {r.yrS:.2f}% | {r.rich_predicted:.2f}% | {r.yrC:.2f}% | {fmt(r.rich)} | {fmt(r.poor)} | {fmt(r.difference)} |')
(HERE/'countries.md').write_text('\n'.join(notes)+'\n')
g=x.query("route=='conditional'").copy()
assert len(g)==23
fig=plt.figure(figsize=(11.8,8.2),facecolor='white')
def text(a,b,s,size=10,c=navy,w='normal',ha='left'):
    fig.text(a,b,s,fontsize=size,color=c,fontweight=w,va='center',ha=ha)
def line(x1,x2,y,col=light):
    fig.add_artist(Line2D([x1,x2],[y,y],color=col,linewidth=.8,transform=fig.transFigure))
text(.05,.947,'Did richer households pull ahead at the next level?',20,navy,'bold')
text(.051,.895,'Across 23 countries, I compared primary completion in two successive surveys. I then asked how many primary completers',11)
text(.051,.867,'had finished lower secondary by the third survey. Each survey covers a different sample of people aged 15–24.',11)
line(.05,.95,.837)
for i,key in enumerate(['rich','difference']):
    start=.076+i*.471
    col=teal if i==0 else rust
    text(start,.79,['Richer group’s change above expectation','Richer group’s excess less poorer group’s'][i],11.7,col,'bold')
    text(start,.755,'Percentage points per decade, after primary catch-up',9.4,muted)
    ax=fig.add_axes([start,.345,.39,.37])
    ax.spines[:].set_visible(False)
    ax.set_xlim(-1.2,26.4);ax.set_ylim(-17,20)
    ax.set_xticks(np.arange(0,26,5));ax.set_yticks(np.arange(-15,21,5))
    ax.tick_params(length=0,labelsize=9.3,colors=muted,pad=6)
    ax.grid(axis='y',color='#E0E8EB',lw=.6)
    ax.axhline(0,color='#7A919A',lw=.9)
    ax.set_axisbelow(True)
    ax.set_xlabel('Earlier primary catch-up, points per decade',fontsize=10.2,labelpad=10,color=navy)
    k=g.x.to_numpy()*10;y=g[key].to_numpy();b,a=np.polyfit(k,y,1)
    ax.plot([0,k.max()],[a,a+b*k.max()],lw=1.6,c=col,zorder=2)
    for yes in [True,False]:
        mask=(k>0) if yes else (k==0)
        ax.scatter(k[mask],y[mask],s=48 if yes else 40,c=col if yes else muted,
                   marker='o' if yes else 'D',zorder=3,edgecolor='white',linewidth=.8)
    labels=([('CMR',8,0),('LSO',8,2),('NPL',-8,5),('SLE',-7,-11),('KEN',8,-1)] if i==0 else
        [('CMR',8,-1),('LSO',-7,5),('NPL',-7,-9),('SLE',-7,10),('COL',8,-3)])
    for code,dx,dy in labels:
        r=g[g.iso3==code].iloc[0]
        ax.annotate(r.country,xy=(10*r.x,r[key]),xytext=(dx,dy),textcoords='offset points',
                    ha='left' if dx>0 else 'right',va='center',fontsize=8.7,color=navy)
    s=stats[(stats.route=='conditional')&(stats.contrast==key)].iloc[0]
    assert abs(b*10-s.beta)<1e-8
    text(start,.229,f'Per 10 points of catch-up   {fmt(s.beta)}   (95% interval  {fmt(s.lo)} to {fmt(s.hi)})',10.2,col,'bold')
line(.05,.95,.196)
text(.05,.158,'Each circle represents one country where the poorer group gained on the richer group. Diamonds mark countries with no qualifying',9.8,muted)
text(.05,.13,'catch-up. Both panels use the same countries. The lines summarize the slopes. Intervals use a country jackknife with the benchmark',9.8,muted)
text(.05,.102,'refitted each time. The benchmark estimates each group’s pace from other countries, given starting rates, the existing gap and time.',9.8,muted)
text(.05,.054,'UNESCO WIDE, April 2026   ·   Demographic and Health Surveys   ·   Dr. Trey Menefee   ·   MASSMECH',9.4,navy)
fig.savefig(HERE/'competition.pdf',metadata={'CreationDate':None,'ModDate':None})
fig.savefig(HERE/'competition.png',dpi=190)
