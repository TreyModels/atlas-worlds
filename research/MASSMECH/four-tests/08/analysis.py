"""Subic ad aggregates only, with national ILOSTAT context."""
import matplotlib; matplotlib.use('Agg')
import matplotlib.pyplot as plt
import numpy as np,pandas as pd
read=lambda name: pd.read_csv('inputs/'+name+'.csv')
a=read('annual_main').set_index('year')
b=read('floors_main').set_index('year')
pairs=read('paired_changes').query("sample=='all'").set_index('outcome')
c=read('comparisons').query("sample=='main' and comparison=='post'")
assert (a.college==a.degree+a.level).all()
assert (a.n==b.sum(axis=1)).all()
assert (pairs.pairs==pairs['up']+pairs.down+pairs.equal).all()
print('total',a.n.sum())
for lo,hi in [(2015,2015),(2016,2018),(2019,2025)]:
 row=a.loc[lo:hi].sum()
 floor=b.loc[lo:hi].sum()
 print(lo,hi,row[['n','college','degree','level','high','shs','known']].to_dict())
 print('degree given known',row.degree/row.known,'college given known',row.college/row.known)
 print('generic pool',floor.generic_complete,'SHS',floor.senior_complete,'JHS',floor.junior_complete)
print('post variation in explicit minima',100*np.array([row.shs,row.shs+row.high])/row.n)
print('pp of total college change due to attendance',100*(a.loc[2015].level/a.loc[2015].n-row.level/row.n))
print(c.query("outcome=='college'")[['unit','weights','pre','later','change']])
print(read('composition').query('year==2024'))
print(read('ilo_comparisons').query("series=='EAR_EHRA'"))
navy,teal,rust="#162E42","#12665E","#B34E30"
plt.rcParams.update({'font.size':9.2,'axes.spines.top':False,'axes.spines.right':False,'axes.edgecolor':'#9DAAB2','axes.labelcolor':navy,'text.color':navy,'pdf.fonttype':42})
fig,ax=plt.subplots(figsize=(6.12,2.85))
ax.axvspan(2015.5,2018.5,color='#ECDDCB',alpha=.5)
for k,name,col,sym,ls in [('degree','Degree',navy,'o','-'),('level','College attendance',rust,'s','--'),('high','High school, cycle unspecified',teal,'^',':')]:
 ax.plot(a.index,100*a[k]/a.n,marker=sym,label=name,c=col,ls=ls,lw=1.45,ms=4.5)
ax.set_xticks(a.index,labels=[str(i) if i in [2015,2020,2025] else str(i)[2:] for i in a.index])
ax.set(ylabel='Share of advertisements (%)',ylim=(0,42),xlim=(2014.7,2025.3))
ax.text(2017,39,'Transition',ha='center',va='center')
ax.legend(loc='lower center',bbox_to_anchor=(.5,1),ncol=3,frameon=False,handlelength=1.5,columnspacing=1,fontsize=8.7)
fig.tight_layout(pad=.5); fig.savefig('figures/trend.pdf')
fig,ax=plt.subplots(figsize=(6.12,2.65))
ax.axvline(0,c='#8C989A',lw=.8)
for i,(key,name) in enumerate([('college','Any college'),('level','Attendance only'),('degree','Graduation'),('narrow_degree','Graduation, narrow'),('high','Generic high school')]):
 r=pairs.loc[key]
 col=teal if r.change<0 else rust
 ax.plot(100*np.array([r.leave_one_low,r.leave_one_high]),[i,i],lw=2.3,c=col)
 ax.plot(100*r.change,i,marker='o' if r.change<0 else '^',c=col,ms=6.8)
ax.set_yticks(range(5),['Any college','Attendance only','Graduation','Graduation, narrow','Generic high school'])
ax.invert_yaxis()
ax.set(ylim=(4.5,-.5),xticks=range(-4,4),xlim=(-4.6,3),xlabel='Change in stated minimum (percentage points)')
fig.tight_layout(pad=.5);fig.savefig('figures/match.pdf')
