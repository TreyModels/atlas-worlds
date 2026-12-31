from pathlib import Path
import numpy as np,pandas as pd
root=Path(__file__).resolve().parent
def read(p):return pd.read_csv(p)
a=read('eight-studies/04/data/enrolment.csv').query("stage=='primary'").set_index('code')
b=read('eight-studies/04/data/births.csv').pivot(index='code',columns='year',values='Births')*1000
v=read('council-dec30/birth_clock/calendar.csv').query('stage==1')
v=v.groupby('code').agg(entry=('entry','first'),duration=('duration','first'),e=('entry','nunique'),d=('duration','nunique'),n=('entry','count'),m=('duration','count'))
h=read('council-dec30/birth_clock/histories.csv').query('stage==1').set_index('code')
a=a.join(v).join(h.verified)
a['stable']=(a.e==1)&(a.d==1)&(a.n==20)&(a.m==20)
a['six']=a.stable&(a.entry==6)
a['gain_n']=a.n1-a.n0
for label,offset,count in [('sixlag',6,1),('jan',7,1),('stock6',6,6),('stockjan',7,6),('local',None,None),('localjan',None,None)]:
 def births(row,t):
  if offset is None and not row.stable:return np.nan
  age=offset or int(row.entry)+(label=='localjan')
  width=count or int(row.duration)
  return b.loc[row.name,list(range(t-age-width+1,t-age+1))].sum(min_count=width)
 for year,k in [(2000,'0'),(2019,'1')]:a[label+k]=a.apply(births,axis=1,t=year)
 a[label]=a.n0*(a[label+'1']/a[label+'0']-1)
a['resident']=a.n0*(a.p1/a.p0-1)
a.to_csv(root/'countries.csv')
print('stable',a.stable.sum(),a.six.sum(),len(a))
for key,f in [('all',a),('six',a[a.six]),('stable',a[a.stable]),('verified',a[a.stable & a.verified.eq(1)])]:
 g=f[f.gain_n>0]
 print(key,len(g),round(g.gain_n.sum()/1e6,2))
 for k in ['sixlag','jan','stock6','stockjan','local','localjan','resident']:
  x=g.dropna(subset=[k])
  if len(x):print(k,len(x),round(x[k].sum()/1e6,2),round(x[k].sum()/x.gain_n.sum()*100,1),round((x[k]/x.gain_n).median()*100,1),sum(x[k]>0),sum(x[k]>=x.gain_n))
z=read('did-fifteen/national.csv.gz').query('2000<=year<=2019 and code in @a.index').copy()
z=z[z.code.isin(a.index[a.six])].set_index(['code','year']).sort_index()
def get(t):
 return np.array([b.loc[c,y-t] for c,y in z.index])
z['sixlag']=get(6)
z['stock6']=sum(get(i) for i in range(6,12))
z['local']=[sum(b.loc[c,y-j] for j in range(6,6+int(a.loc[c,'duration']))) for c,y in z.index]
z['resident']=np.exp(z.primary_age/100)
z['roll']=np.exp(z.primary_pupils/100)
z=z[['roll','sixlag','stock6','local','resident']]
z.to_csv(root/'annual.csv')
for horizon in [1,3,6]:
 w=100*np.log(z/z.groupby(level=0).shift(horizon)).dropna()
 print('horizon',horizon,len(w),w.index.get_level_values(0).nunique())
 for k in ['sixlag','stock6','local','resident']:
  loss=(w[k]-w.roll)**2
  base=w.roll**2
  print(k,round(100*(1-loss.sum()/base.sum()),1),round(np.sqrt(loss.mean()),2),round(np.sqrt(base.mean()),2))
g=a[a.six&a.gain_n.gt(0)]
print('excluding India',g.drop('IND')[['sixlag','local','gain_n']].sum())
print('signed and capped',[(k,round(g[k].clip(lower=0).clip(upper=g.gain_n).sum()/g.gain_n.sum()*100,1)) for k in ['sixlag','local']])
scores=[]
for horizon in [1,3,6]:
 w=100*np.log(z/z.groupby(level=0).shift(horizon)).dropna()
 for k in ['sixlag','stock6','local','resident']:
  loss=(w[k]-w.roll)**2
  base=w.roll**2
  scores.append(dict(years=horizon,series=k,windows=len(w),countries=w.index.get_level_values(0).nunique(),rmse=np.sqrt(loss.mean()),flat_rmse=np.sqrt(base.mean()),improvement=1-loss.sum()/base.sum()))
pd.DataFrame(scores).to_csv(root/'scores.csv',index=False)
