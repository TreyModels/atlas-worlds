from pathlib import Path
import numpy as np,pandas as pd,functools
D=Path(__file__).resolve().parent
R=D/'results'
ST=['primary','lower','upper','tertiary']
CATS=['down','flat','up']
blocks={'economy':['income_change','urban','wage','wage_change'],
        'demography':['age_change','fertility','fertility_change'],
        'adjacent':['adj_level','adj_change'],'staff':['staff_change','staff_density'],
        'public':['spend','spend_change'],'household':['private','private_change','house_funds'],
        'earnings':['pay','pay_change'],'reach':['mandate','mandate_change','power','dpt'],
        'external':['inside','outside']}
features=sum(blocks.values(),[])
def write(x,name):
    x.to_csv(R/(name+'.csv'),index=False,float_format='%.11g')
def state(a,b):
    return np.select([a>=b,a<=-b],['up','down'],default='flat')
@functools.lru_cache(maxsize=1)
def basepanel():
    x=pd.read_csv(D/'data/panel.csv.gz',low_memory=False)
    assert x.groupby(['stage','code']).year.diff().dropna().eq(1).all()
    x['notes']=x.notes.fillna('')
    x['log_income']=np.log(x.income)
    x['spending']=100*np.log(x.real_total/x.population)
    x['density']=100*np.log(x.staff/x.age)
    a=x.pivot(index=['code','year'],columns='stage',values='ratio')
    x['adjacent']=pd.concat([a[v].rename('adjacent').reset_index().assign(stage=s) for s,v in zip(ST,['lower','primary','lower','upper'])]).set_index(['code','year','stage']).adjacent.reindex(pd.MultiIndex.from_frame(x[['code','year','stage']])).values
    g=x.groupby(['stage','code'])
    x['movement']=x.ratio-g.ratio.shift(3)
    within=x.groupby(['stage','year','region']).movement
    total=x.groupby(['stage','year']).movement
    n=within.transform('count');tot=total.transform('count');v=within.transform('sum')
    k=n-x.movement.notna().astype(int)
    x['region_change']=(v-x.movement.fillna(0))/k.where(k>=3)
    x['world_change']=(total.transform('sum')-v)/(tot-n).where(tot-n>=10)
    for shift,pref in [(1,'p_'),(-3,'now_'),(-6,'later_')]:
        b=g.shift(shift)
        a=g.shift(shift+3)
        z={f:b[v] for f,v in [('urban','urban'),('wage','wage_emp'),('fertility','fertility'),('adj_level','adjacent'),('staff_density','density'),('spend','spending'),('private','private_share'),('house_funds','H'),('pay','W'),('mandate','duration'),('power','electricity'),('dpt','dpt'),('inside','region_change'),('outside','world_change')]}
        for f,v in [('wage','wage_emp'),('fertility','fertility'),('adj','adjacent'),('spend','spending'),('private','private_share'),('mandate','duration'),('pay','W')]:
            z[f+'_change']=b[v]-a[v]
        z['pay_change']=z['pay_change'].where(b.source.eq(a.source)&b.notes.eq(a.notes))
        for f in ['income','age','staff']:
            z[f+'_change']=100*np.log(b[f]/a[f])
        assert set(z)==set(features)
        for f in z:x[pref+f]=z[f]
    return x
def windows(kind='main',ledger=False):
    x=basepanel().copy()
    g=x.groupby(['stage','code'])
    gap=0 if kind=='adjoining' else 1
    threshold={'narrow':1.5,'wide':5}.get(kind,3)
    x['previous_start']=g.ratio.shift(3+gap)
    x['previous']=g.ratio.shift(gap)-x.previous_start
    x['end_ratio']=g.ratio.shift(-3)
    x['end_age']=g.age.shift(-3);x['end_roll']=g.roll.shift(-3)
    x['change']=x.end_ratio-x.ratio
    x['droll']=x.end_roll-x.roll
    x['pupils']=50*x.droll*(1/x.age+1/x.end_age)
    x['population']=50*(x.roll+x.end_roll)*(1/x.end_age-1/x.age)
    x['unflagged']=x.clean.eq(1)&g.clean.shift(3+gap).eq(1)&g.clean.shift(gap).eq(1)&g.clean.shift(-3).eq(1)
    x=x[x.year.between(2002,2016 if kind=='early' else 2021)].copy()
    if kind=='spaced':x=x[(x.year-2002)%3==0].copy()
    x['eligible']=x[['income','previous','change']].notna().all(axis=1)
    if kind=='clean':x['eligible'] &= x.unflagged
    if ledger:return x
    x=x[x.eligible].copy()
    x['outcome']=state(x.change,threshold)
    x['prior']=state(x.previous,threshold)
    x['regained']=x.end_ratio>=x.previous_start
    np.testing.assert_allclose(x.pupils+x.population,x.change,atol=1e-9)
    return x.reset_index(drop=True)
if __name__=='__main__':
    q=windows(ledger=True)
    write(q[['stage','code','year','income','previous','ratio','end_ratio','unflagged','eligible']],'eligibility')
    print(windows().groupby('stage').code.agg(['size','nunique']))
