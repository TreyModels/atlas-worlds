"""Keep the old and revised NBS age series separate. No annual pooling across the break."""
import pandas as pd
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.ticker import MultipleLocator

def read(file):
    return pd.read_csv(file,parse_dates=['month'],date_format='%Y-%m').set_index('month')
before=pd.concat([read('legacy.csv'),read('nbs.csv').drop(columns='source')])
after=read('revised.csv')
assert before.index.equals(pd.date_range('2018-01','2023-06',freq='MS'))
assert after.index.equals(pd.date_range('2023-12','2026-11',freq='MS'))
assert before.age16_24.notna().all() and after.notna().all().all()
assert before[before.age25_59.isna()].index.strftime('%Y-%m').tolist()==['2023-01']
monthly=pd.concat([before.assign(definition="old"),after.assign(definition="students_excluded")])
monthly=monthly.reindex(pd.date_range('2018-01','2026-11',freq='MS')).rename_axis('month')
monthly.loc[monthly.definition.isna(),'definition']='publication_suspended'
monthly.to_csv('monthly.csv',date_format='%Y-%m')
rows=[]
for mode,df in [('old',before),('students_excluded',after)]:
    for year,x in df.groupby(df.index.year):
        for variable,series in x.items():
            obs=series.dropna()
            rows.append(dict(definition=mode,year=year,age=variable[3:].replace('_','-'),
                months=len(obs),first=obs.index.min().month,last=obs.index.max().month,
                monthly_mean_pct=obs.mean(),complete_calendar_year=len(obs)==12))
pd.DataFrame(rows).to_csv('annual.csv',index=False,float_format='%.4f')
print(pd.DataFrame(rows).to_string(index=False))
for tag,frame in [('old',before),('revised',after)]:
    stats=[]
    for year,x in frame.groupby(frame.index.year):
        for period,start,end in [('Jan-Jun',1,6),('Jan-Nov',1,11),('Jun-Aug',6,8),('Jul-Nov',7,11)]:
            values=x.loc[x.index.month.isin(range(start,end+1))]
            if len(values)!=end-start+1:continue
            stats.append(dict(year=year,window=period,**values.mean().to_dict()))
    pd.DataFrame(stats).to_csv('comparable-'+tag+'.csv',index=False,float_format='%.4f')
fig,ax=plt.subplots(figsize=(11,5.3))
for data in [before,after]:
    for k,s in data.items():
        color={'age16_24':'#923e18','age25_29':'#296766','age25_59':'#555e66','age30_59':'#555e66'}[k]
        ax.plot(s.index,s,color=color,lw=2)
        y=s.iloc[-1]
        ax.annotate(k[3:].replace('_','–'),(s.index[-1],y),xytext=(5,0),textcoords='offset points',color=color,va='center')
ax.axvspan(pd.Timestamp('2023-07-01'),pd.Timestamp('2023-12-01'),color='#F1EDE3')
ax.text(pd.Timestamp('2023-09-15'),11,'Publication suspended',rotation=90,ha='center',va='center',fontsize=9)
ax.set_title('China’s urban unemployment by age',loc='left',fontweight='bold')
ax.set_ylabel('Percent of the labor force')
ax.set_xlim(pd.Timestamp('2018-01'),pd.Timestamp('2027-05'))
ax.set_xticks(pd.date_range('2018-01','2026-01',freq='YS'),labels=[str(y) for y in range(2018,2027)])
ax.set_ylim(0,25)
ax.yaxis.set_major_locator(MultipleLocator(5))
ax.spines[['top','right']].set_visible(False)
ax.grid(axis='y',linewidth=.5,alpha=.35)
ax.text(pd.Timestamp('2018-02'),23,'Original definition',fontsize=10)
ax.text(pd.Timestamp('2024-01'),23,'Students excluded',fontsize=10)
fig.subplots_adjust(left=.085,right=.96,top=.92,bottom=.18)
fig.text(.085,.035,'Source  China National Bureau of Statistics, monthly reports and published compilations. No overlap between definitions.',fontsize=8)
fig.savefig('youth.png',dpi=200)
fig.savefig('youth.pdf')
