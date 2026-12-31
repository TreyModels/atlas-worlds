from diverge import *
from scipy.optimize import linear_sum_assignment
z=cohort(1998,2018,40)
a=z[z.group=='fast']
b=z[z.group=='slow']
def pair(keys,limits):
    diff=(a[keys].to_numpy()[:,None,:]-b[keys].to_numpy()[None,:,:])/np.array(limits)
    dist=np.linalg.norm(diff,axis=2)
    dist[~(np.abs(diff)<=1).all(axis=2)]=1e6
    i,j=linear_sum_assignment(dist)
    keep=dist[i,j]<1e6
    return a.iloc[i[keep]].reset_index(),b.iloc[j[keep]].reset_index()
pairs=[]
for mode,keys,limits in [('school income',['school','income'],[7,.55]),('school income jobs',['school','income','wage','admin_rate'],[7,.55,12,12]),('electricity',['school','income','electricity'],[7,.55,15])]:
    u,v=pair(keys,limits)
    x=u.join(v,rsuffix='_slow')
    x['mode']=mode
    pairs.append(x)
    print(mode,len(x),list(zip(u.code,v.code)))
    for k in ['school','school_gain','income','wage','wage_gain','admin_rate_gain','paid_gain','electricity_gain','income_gain','fertility_gain']:
        diff=(u[k]-v[k]).dropna()
        if len(diff)>1:print(k,len(diff),round(diff.mean(),2),round(diff.median(),2))
pd.concat(pairs).to_csv(out/'pairs.csv',index=False)
s=d.reset_index().dropna(subset=['survey']).query('code in @z.index')
s1=s.query('1996<=year<=2003').assign(dist=lambda x:abs(x.year-1998)).sort_values(['dist','year']).drop_duplicates('code')
s2=s.query('2015<=year<=2021').assign(dist=lambda x:abs(x.year-2018)).sort_values(['dist','year']).drop_duplicates('code')
k=['code','year','survey','school','electricity','paid','admin_rate','wage','income']
x=s1[k].merge(s2[k],on='code',suffixes=('','_end')).set_index('code')
x['years']=x.year_end-x.year
x['catchup']=(x.survey_end-x.survey)*2/x.years
x['modelled']=(x.school_end-x.school)*2/x.years
x['base_group']=z.group
print('reported',len(x),'correlation',x.catchup.corr(x.modelled))
for y in ['electricity','paid','admin_rate','wage','income']:
    x[y+'_gain']=(x[y+'_end']-x[y])*20/x.years
    f=fit(x,y+'_gain','catchup',list(dict.fromkeys(['survey','income',y])))
    print(y,f)
x.to_csv(out/'reported.csv')
print('electricity checks')
z['catchup']=z.school_gain/10
z['africa']=d.xs(1998,level='year').region.str.contains('Africa').astype(float)
for ctl in [['school','income','electricity'],['school','income','electricity','africa','fertility','urban_share'],['school','income','electricity','income_gain','pop_log_gain']]:
    print(ctl,fit(z,'electricity_gain','catchup',ctl))
    estimates=[fit(z.drop(i),'electricity_gain','catchup',ctl)['estimate'] for i in z.index]
    print(min(estimates),max(estimates))
print('counts')
print(z.groupby('group',observed=True).agg(paid=('paid_count_gain',lambda x:sum(x>0)),admin=('admin_count_gain',lambda x:sum(x>0)),paid_n=('paid_count_gain','count'),admin_n=('admin_count_gain','count')))
