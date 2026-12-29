"""Draw all 170 matched intervals, separated by gains in average schooling."""
import csv,os
from pathlib import Path
for k in ('OMP_NUM_THREADS','MKL_NUM_THREADS','OPENBLAS_NUM_THREADS','VECLIB_MAXIMUM_THREADS'):
    os.environ[k]='1'
import matplotlib as mpl
mpl.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.lines import Line2D
mpl.rcParams.update({'font.family':'DejaVu Sans','pdf.fonttype':42,'axes.unicode_minus':True})
root=Path(__file__).resolve().parent
with open(root/'windows.csv') as f: rows=list(csv.DictReader(f))
assert len(rows)==170
navy='#162f41';muted='#415d6a';line='#d3e0e4';teal='#006b70';rust='#ad421f'
fig=plt.figure(figsize=(10,7.28),facecolor='white')
def text(x,y,s,fs=10,c=navy,weight='normal',align='left'):
    fig.text(x,y,s,fontsize=fs,ha=align,va='center',color=c,weight=weight)
def rule(y):
    fig.add_artist(Line2D([.032,.97],[y,y],lw=.85,color=line,transform=fig.transFigure))
text(.033,.96,'EDUCATION AND EMPLOYMENT     /     34 SYSTEMS     /     1975–2005',9,teal,'bold')
text(.033,.905,'Did employment and output shift out of agriculture together?',16.4,navy,'bold')
text(.033,.855,'Each point shows how the share outside agriculture changed over ten years, in percentage points.',10.8)
text(.033,.821,'The panels separate intervals by the change in mean schooling among people aged 15–64.',10.8)
for i,large in enumerate(('1','0')):
    sub=[r for r in rows if r['large']==large]
    left=.096+.465*i
    ax=fig.add_axes([left,.307,.394,.434])
    ax.set_xlim(-9,23);ax.set_ylim(-16,16)
    ax.set_xticks([-5,0,5,10,15,20]);ax.set_yticks(range(-15,16,5))
    ax.set_axisbelow(True)
    ax.grid(color=line,lw=.55)
    ax.axhline(0,color=muted,lw=.85)
    ax.axvline(0,color=muted,lw=.85)
    for spine in ax.spines.values():spine.set_visible(False)
    ax.tick_params(axis='both',labelsize=9,length=0,labelcolor=muted,pad=5)
    ax.set_xlabel('Share of employment outside agriculture',color=navy,labelpad=8,fontsize=10)
    if i==0:ax.set_ylabel('Share of value added outside agriculture',color=navy,labelpad=8,fontsize=10)
    title='Schooling rose by at least a year' if i==0 else 'Schooling rose by less or fell'
    text(left,.773,title,11.3,navy,'bold')
    n=0
    for r in sub:
        x,y=float(r['de']),float(r['dq'])
        assert -9<x<23 and -16<y<16
        opp=x*y<0
        n+=opp
        ax.plot(x,y,'D' if opp else 'o',ms=5.2 if opp else 5.9,
                mec='white' if opp else teal,mew=.65 if opp else 1,
                mfc=rust if opp else 'none',alpha=.93 if opp else .84,zorder=4 if opp else 3)
    assert (n,len(sub))==[(30,101),(19,69)][i]
    text(left,.206,f'Opposite directions in {n} of {len(sub)} intervals',10.5,rust,'bold')
    text(left,.173,f'{len(set(r["code"] for r in sub))} systems contributed intervals to this panel.',9.6,muted)
rule(.146)
text(.033,.117,'Diamonds show opposite directions. Circles show all other intervals. A share can fall while the amount rises.',9.4)
text(.033,.083,'The five intervals start at five-year steps from 1975 through 1995. They overlap. Value added uses 2005 prices.',9.4)
text(.033,.044,'Sources   Lee and Lee (2016) via Our World in Data and the Groningen 10-Sector Database (2014 release).',9.1,muted)
fig.savefig(root/'sectors.pdf',metadata={'CreationDate':None,'ModDate':None})
fig.savefig(root/'sectors.png',dpi=180)
