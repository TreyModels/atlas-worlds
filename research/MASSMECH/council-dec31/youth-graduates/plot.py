from pathlib import Path
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import pandas as pd
root=Path(__file__).resolve().parent
x=pd.read_csv(root/'peers.csv')
plt.rcParams.update({'font.family':'DejaVu Sans','font.size':10,'pdf.fonttype':42,
                     'axes.spines.top':False,'axes.spines.right':False,'axes.spines.left':False})
ink,grey,blue,orange='#152c43','#536475','#17638c','#b74d1f'
fig=plt.figure(figsize=(10.2,5.9))
fig.text(.055,.916,'Graduation and youth unemployment, 2019–23',fontsize=18,color=ink,weight='bold')
fig.text(.055,.849,'Countries where GDP per person grew and adult employment fell',fontsize=11.5,color=grey)
for i,(col,title,n,label) in enumerate([('completion','Upper-secondary completion',26,'Change in modelled completion (points)'),
                                      ('degree','First-degree graduation',14,'Change in gross graduation ratio (points)')]):
    ax=fig.add_axes([.108+.46*i,.235,.36,.5])
    s=x.dropna(subset=[col])
    assert len(s)==n
    ax.set_title(f'{title}   /   {n} countries',fontsize=11,color=ink,weight='bold',pad=13)
    ax.set_ylim(-11,7.2)
    ax.set_xlim((-1.4,10.2) if i==0 else (-3,24))
    ax.set_yticks([-10,-5,0,5])
    ax.set_xlabel(label,fontsize=9.5,labelpad=8,color=ink)
    if i==0:ax.set_ylabel('Change in youth unemployment (points)',fontsize=9.5,color=ink,labelpad=7)
    ax.grid(axis='y',color='#dce3e8')
    ax.axhline(0,color='#8b9aa7',lw=1)
    ax.set_axisbelow(True)
    ax.scatter(s[col],s.during_youth,color=blue,s=30,alpha=.78)
    for code,name in [('CHN','China'),('MNG','Mongolia')]:
        z=s[s.code.eq(code)].iloc[0]
        ax.scatter(z[col],z.during_youth,color=orange,s=48,zorder=4)
        ax.annotate(name,(z[col],z.during_youth),xytext=(-7,5),textcoords='offset points',ha='right',color=orange,fontsize=10,weight='bold')
fig.text(.055,.078,'The 28-country sample has incomplete graduation coverage. The first-degree ratio covers ISCED 6 and 7 and excludes short-cycle college.',fontsize=8.6,color=grey)
fig.text(.055,.034,'Source  UNESCO Institute for Statistics, ILO and World Bank. Youth unemployment covers ages 15–24. MASSMECH calculations.',fontsize=8.6,color=grey)
for ext in ['png','pdf']:
    fig.savefig(root/('graduation.'+ext),dpi=170,metadata={'CreationDate':None,'ModDate':None} if ext=='pdf' else None)
