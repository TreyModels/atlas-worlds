"""Draw vector figures directly from the stored forecasts and paired scores."""
import matplotlib as mpl
mpl.use('Agg')
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
mpl.rcParams.update({'font.family':'DejaVu Sans','font.size':9,'pdf.fonttype':42,'axes.spines.top':False,
                     'axes.spines.bottom':False,'axes.spines.left':False,'axes.spines.right':False})
ink='#142f43'; teal='#00685e'; rust='#a23f17'; muted='#455966'; pale='#e0e8eb'
def decorate(ax):
    ax.axvline(0,lw=1,color=muted,zorder=1)
    ax.set_axisbelow(True)
    ax.grid(axis='x',color=pale,lw=.6)
    ax.tick_params(axis='both',length=0,labelsize=8,colors=ink)
    ax.set_yticks([])
def output(fig,name):
    fig.savefig('figures/'+name+'.pdf',metadata={'CreationDate':None,'ModDate':None})
    plt.close(fig)
def charts():
    p=pd.read_csv('scores/paired.csv').query('base=="base"').set_index(['sample','added'])
    rows=[('national','intake',8,'All 855 dates'),('national_delay','intake',6,'Current'),
          ('national_delay','lag1',5,'One year late'),('national_delay','lag2',4,'Two years late'),
          ('features','intake',2,'Five-year growth'),('features','annual',1,'Annual growth'),('features','latest',0,'Latest count')]
    fig,axes=plt.subplots(1,2,figsize=(6.20,3.20))
    fig.subplots_adjust(left=.255,right=.985,bottom=.11,top=.875,wspace=.13)
    for j,(ax,metric,title,scale,extent,ticks) in enumerate(zip(axes,['mse','mae'],
            ['Squared log error (%)','Pupil error (thousands)'],[1,1000],[(-26,11),(-15,39)],[[-20,-10,0,10],[-10,0,10,20,30]])):
        decorate(ax)
        ax.set(xlim=extent,ylim=(-.5,8.6),xticks=ticks)
        ax.set_title(title,loc='left',fontsize=9,fontweight='bold',color=ink,pad=9)
        if not j:
            for y,txt in [(7,'Reporting lag · 498 dates'),(3,'Measure · 799 dates')]:
                ax.text(-.67,y,txt,transform=ax.get_yaxis_transform(),color=ink,va='center',fontsize=8.2,fontweight='bold')
        for sample,model,y,label in rows:
            q=p.loc[(sample,model)]
            v,lo,hi=[q[metric+k]/scale for k in ('','_lo','_hi')]
            color=teal if j==0 else rust
            ax.plot([lo,hi],[y,y],color=color,lw=1.35,zorder=3)
            ax.plot(v,y,'o' if j==0 else 's',ms=5.3,color=color,mec='white',mew=.5,zorder=4)
            if not j: ax.text(-.67,y,label,transform=ax.get_yaxis_transform(),va='center',fontsize=8.5,color=ink)
    output(fig,'national')
    t=pd.read_csv('scores/texas.csv').sort_values('year',ascending=False)
    fig,ax=plt.subplots(figsize=(6.2,2.84))
    fig.subplots_adjust(left=.215,right=.84,bottom=.17,top=.77)
    decorate(ax)
    ax.set(xlim=(-26,31),ylim=(-.5,6.5),xticks=[-20,-10,0,10,20,30])
    ax.set_xlabel('Forecast minus reported enrolment (thousands of pupils)',fontsize=8.5,color=ink)
    for y,(_,r) in enumerate(t.iterrows()):
        a=(r.base-r.actual)/1000
        b=(r.intake-r.actual)/1000
        ax.plot([a,b],[y,y],color='#8399a3',lw=1.6)
        ax.plot(a,y,'o',mfc='white',mec=ink,mew=1.4,ms=6.2,label='Repeat Grade 7' if not y else None)
        ax.plot(b,y,'D',mfc=rust,mec='white',mew=.5,ms=6.3,label='Advance Grade 6' if not y else None)
        ax.text(-.325,y,f'{int(r.year)+1}–{int(r.year)%100+2:02d}',transform=ax.get_yaxis_transform(),va='center',color=ink)
        ax.text(1.23,y,f'{r.actual:,.0f}',transform=ax.get_yaxis_transform(),va='center',ha='right',color=ink)
    ax.text(-.325,7,'Target year',transform=ax.get_yaxis_transform(),color=ink,fontweight='bold',fontsize=8.4)
    ax.text(1.23,7,'Actual roll',transform=ax.get_yaxis_transform(),color=ink,fontweight='bold',ha='right',fontsize=8.4)
    ax.legend(loc='lower center',bbox_to_anchor=(.48,1.02),ncol=2,frameon=False,fontsize=8.4,handletextpad=.2,columnspacing=1)
    output(fig,'texas')
if __name__=='__main__': charts()
