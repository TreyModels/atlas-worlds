"""Standalone figures from the frozen country comparisons."""
from pathlib import Path
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import pandas as pd
import numpy as np

root=Path(__file__).resolve().parent
plt.rcParams.update({'font.family':'DejaVu Sans','font.size':10,'pdf.fonttype':42,
                     'axes.spines.top':False,'axes.spines.right':False,
                     'axes.labelcolor':'#223349','xtick.color':'#334760','ytick.color':'#334760'})
ink='#152c43'
blue='#16638c'
orange='#b74e18'
grey='#5e6774'


def save(fig,name):
    for kind in ['pdf','png']:
        fig.savefig(root/(name+'.'+kind),dpi=170,facecolor='white',
                    metadata={'CreationDate':None,'ModDate':None} if kind=='pdf' else None)
    plt.close(fig)


def horizon():
    d=pd.read_csv(root/'cohort_timing.csv')
    d=d.query("spec=='profile_common' and source=='reported'").copy()
    d['lag']=d.term.str.split('_').str[-1].astype(int)
    d=d[d.lag.between(0,10)].sort_values('lag',ascending=False)
    fig,ax=plt.subplots(figsize=(9.4,5.9))
    fig.subplots_adjust(left=.12,right=.95,top=.77,bottom=.23)
    fig.text(.06,.92,'When did unemployment predict completion?',fontsize=18,color=ink,weight='bold')
    fig.text(.06,.86,'Upper-secondary completion, 973 survey pairs in 122 countries',fontsize=11,color=grey)
    ax.axvspan(2.5,7.5,color='#e6f0f4',zorder=0)
    ax.axhline(0,color=grey,lw=.9,ls='--')
    ax.grid(axis='y',color='#e1e5ea',lw=.6)
    ax.errorbar(d.lag,d.estimate,yerr=[d.estimate-d.low,d.high-d.estimate],fmt='o',capsize=3.5,
                lw=1.5,markersize=6,color=blue,zorder=5)
    ax.set_xlim(10.5,-.5)
    ax.set_xticks(range(11))
    ax.set_ylim(-1.1,2.04)
    ax.set_ylabel('Completion difference (percentage points)')
    ax.set_xlabel('Years before the completion survey',labelpad=8)
    ax.text(5,1.83,'Typical school years',ha='center',color=blue,weight='bold')
    ax.text(0,-.98,'Survey year',color=grey,ha='center',fontsize=9)
    fig.text(.06,.092,'Each point uses a five-point increase in unemployment at ages 15–24 at a single lag. Bars show 95% country-clustered intervals.',fontsize=8.6,color=grey)
    fig.text(.06,.057,'Shading shows the exposure window for a three-year course. All estimates use the same countries and survey dates.',fontsize=8.6,color=grey)
    fig.text(.06,.022,'Sources  UNESCO Institute for Statistics and ILO modelled estimates via the World Bank. MASSMECH calculations.',fontsize=8.5,color=grey)
    save(fig,'completion_timing')


def global_china():
    x=pd.read_csv(root/'world_china.csv').query("year>=2000 and code in ['WLD','CHN']")
    fig,axes=plt.subplots(1,2,figsize=(10.3,5.2))
    fig.subplots_adjust(left=.09,right=.92,top=.76,bottom=.22,wspace=.37)
    fig.text(.055,.91,'Youth unemployment and tertiary enrolment',fontsize=18,weight='bold',color=ink)
    fig.text(.055,.85,'China and the world, 2000–25',fontsize=11,color=grey)
    for ax,field,title,top in zip(axes,['youth_u','tertiary_gross'],
                                  ['Unemployment at ages 15–24','Tertiary gross enrolment'],[22,88]):
        for country,label,color,style in [('CHN','China',blue,'-'),('WLD','World',orange,'--')]:
            z=x[x.code.eq(country)].sort_values('year')
            ax.plot(z.year,z[field],lw=2.4,ls=style,color=color)
            val=z.loc[z.year.eq(2025),field].iloc[0]
            dy=(.8 if country=='CHN' else -.8) if field=='youth_u' else 0
            ax.text(2025.5,val+dy,f'{label}  {val:.1f}%',va='center',color=color,weight='bold',fontsize=9)
        ax.set_xlim(2000,2033)
        ax.set_ylim(0,top)
        ax.set_xticks([2000,2005,2010,2015,2020,2025])
        ax.set_title(title,loc='left',fontsize=12,color=ink,weight='bold',pad=10)
        ax.set_ylabel('Percent')
        ax.grid(axis='y',color='#e1e5ea',lw=.65)
        ax.spines['bottom'].set_bounds(2000,2025)
    fig.text(.055,.10,'Unemployment is a share of the youth labour force. Gross enrolment compares students of all ages with the official age group.',fontsize=8.9,color=grey)
    fig.text(.055,.058,'Sources  World Development Indicators, December 2026. ILO modelled unemployment and UNESCO enrolment. Urban figures use a separate series.',fontsize=8.7,color=grey)
    save(fig,'china_world')


def pulse():
    d=pd.read_csv(root.parent/'china-tertiary'/'pulse.csv').query("province!='总计'")
    fig,ax=plt.subplots(figsize=(8.7,6.2))
    fig.subplots_adjust(left=.15,right=.93,top=.78,bottom=.21)
    fig.text(.06,.922,'China’s larger college classes reached graduation in 2022',fontsize=15.3,color=ink,weight='bold')
    fig.text(.06,.865,'Annual changes in short-cycle college admissions and graduations, 31 provinces',fontsize=10.5,color=grey)
    x=d.entrants/1000
    y=d.graduates/1000
    ax.scatter(x,y,s=40,color=blue,alpha=.86,edgecolors='white',linewidth=.4)
    slope,intercept=np.polyfit(x,y,1)
    path=np.array([x.min(),x.max()])
    ax.plot(path,slope*path+intercept,color=orange,lw=1.7)
    ax.set_xlabel('Change in admissions, 2018 to 2019 (thousands)',labelpad=8)
    ax.set_ylabel('Change in graduates, 2021 to 2022 (thousands)')
    ax.grid(axis='y',lw=.65,color='#e1e5ea')
    ax.set_axisbelow(True)
    ax.text(.03,.91,f'Correlation  {x.corr(y):.2f}',transform=ax.transAxes,color=ink,weight='bold')
    ax.text(.03,.84,f'Rank correlation  {x.corr(y,method="spearman"):.2f}',transform=ax.transAxes,color=ink)
    for name,code in [('Shandong','山东'),('Anhui','安徽'),('Liaoning','辽宁')]:
        idx=d.index[d.province.eq(code)][0]
        ax.annotate(name,(x.loc[idx],y.loc[idx]),xytext=(5,5),textcoords='offset points',fontsize=8,color=ink)
    fig.text(.06,.085,'Each dot is a province of study. The line fits the counts by least squares, with equal weight per province.',fontsize=8.5,color=grey)
    fig.text(.06,.045,'Source  China’s Ministry of Education, regional tables for 2018, 2019, 2021 and 2022. MASSMECH calculations.',fontsize=8.5,color=grey)
    save(fig,'china_graduation')


if __name__=='__main__':
    horizon()
    global_china()
    pulse()
