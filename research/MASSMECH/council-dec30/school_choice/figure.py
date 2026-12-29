"""Public survey comparisons. Rebuild from the released summary and interval tables."""
from pathlib import Path
import csv,os
for k in ('OMP_NUM_THREADS','MKL_NUM_THREADS','OPENBLAS_NUM_THREADS','VECLIB_MAXIMUM_THREADS'):
    os.environ[k]='1'
import matplotlib as mpl
mpl.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.lines import Line2D
from matplotlib.ticker import FuncFormatter
root=Path(__file__).resolve().parent
def read(f):
    with (root/f).open() as fh:return list(csv.DictReader(fh))
g=sorted((r for r in read('intervals.csv') if r['family']=='32'),key=lambda r:float(r['cost']))
src={r['system']:r for r in read('coverage.csv')}
assert len(g)==16 and sum(r['pair']=='+-' for r in g)==7
mpl.rcParams.update({'font.family':'DejaVu Sans','font.size':10,'pdf.fonttype':42,
                     'axes.unicode_minus':True,'pdf.compression':7})
fg='#162f41';gray='#405866';light='#d7e2e6';cost='#a44321';rep='#0b6271'
fig=plt.figure(figsize=(9.55,9.05),facecolor='white')
def label(x,y,s,fs=10,tone=fg,weight='normal',align='left'):
    return fig.text(x,y,s,fontsize=fs,ha=align,va='center',color=tone,weight=weight)
def line(y):
    fig.add_artist(Line2D([.029,.971],[y,y],lw=.75,color=light,transform=fig.transFigure))
label(.03,.966,'SCHOOL CHOICE     /     PISA 2022',9,rep,'bold')
label(.03,.92,'Which parents placed more weight on cost and reputation?',16,fg,'bold')
label(.03,.878,'Gap in the share of pupils whose parents rated each factor important or very important.',11)
label(.03,.852,'Top minus bottom socioeconomic quarter within each system, in percentage points.',11)
ax=fig.add_axes([.267,.198,.532,.577])
ax.set_xlim(-40,25);ax.set_ylim(15.5,-.5)
ax.set_axisbelow(True)
ax.set_xticks([-40,-30,-20,-10,0,10,20])
ax.tick_params(axis='x',length=0,labelcolor=gray,labelsize=9,pad=5)
ax.xaxis.set_major_formatter(FuncFormatter(lambda x,pos: f'{x:+.0f}'.replace('-','−') if x else '0'))
ax.set_yticks([])
for s in ax.spines.values():s.set_visible(False)
ax.grid(axis='x',color=light,lw=.56)
ax.axvline(0,color='#586f7a',lw=1.0)
label(.03,.801,'System',10,fg,'bold')
label(.27,.801,'←  Lower quarter more often',9.2,gray)
label(.795,.801,'Higher quarter more often  →',9.2,gray,align='right')
for x,k,col,shape in [(.844,'Low cost',cost,'o'),(.938,'Reputation',rep,'D')]:
    label(x,.801,k,8.7,col,'bold','center')
    fig.add_artist(Line2D([x],[.822],marker=shape,markersize=5,color=col,transform=fig.transFigure))
line(.783)
def dec(x):return f'{x:+.1f}'.replace('-','−')
for idx,row in enumerate(g):
    yfig=.198+.577*(1-(idx+.5)/16)
    name=row['system'];flags=src[name]['cost_coverage']
    assert flags==src[name]['reputation_coverage']
    label(.03,yfig,name+flags,9.6)
    if idx!=15:line(yfig-.577/32)
    for k,dy,tone,shape,x in [('cost',-.113,cost,'o',.844),('reputation',.113,rep,'D',.938)]:
        y=idx+dy
        a,b,v=[float(row[k+s]) for s in ('_lower','_upper','')]
        assert -40<a<=v<=b<25
        ax.plot([a,b],[y,y],lw=1.38,color=tone,solid_capstyle='round')
        ax.plot(v,y,shape,ms=5.1,mec=tone,mfc=tone if a>0 or b<0 else 'white',mew=1)
        label(x,yfig,dec(v),9.6,tone,'bold' if row['pair']=='+-' else 'normal','center')
line(.148)
label(.03,.126,'Lines show approximate 95% simultaneous intervals for all 32 gaps. Open marks include zero.',9.5)
label(.03,.103,'Bold pairs show both gaps clearly on opposite sides of zero. Parents could endorse both factors.',9.5)
label(.03,.076,'† Coverage 50% to under 75%     ‡ Coverage below 50%     * One or more PISA sampling standards missed.',9,gray)
label(.03,.044,'Source   OECD, PISA 2022 Results, Vol. II, Table II.B1.6.25. Calculations use the published survey standard errors.',8.65,gray)
fig.savefig(root/'priorities.pdf',metadata={'CreationDate':None,'ModDate':None})
fig.savefig(root/'priorities.png',dpi=175,metadata={'Software':'Matplotlib'})
if os.environ.get('QUICK_PREVIEW'):
    fig.savefig(os.environ['QUICK_PREVIEW'],dpi=99)
