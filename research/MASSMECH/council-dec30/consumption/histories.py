"""Construct endpoint histories for each level and one row per country and origin."""
from prepare import D,check,PLAN,PANEL
import numpy as np
import pandas as pd

levels=['primary','lower','upper','tertiary']
pair=['lower','upper']
def log(x):
    return np.log(x.where(x>0))
def build(panel):
    check(D/'PLAN.md',PLAN)
    check(panel,PANEL)
    check(D/'data/consumption.csv.gz','257eee94cdfcf90dbe5ac2ac060ab9d8782d0bc74bfa2ff3495b63dfda9a7271')
    check(D/'data/finance.csv.gz','86c486661a9251117362b09f3c9a8ea2c712b1c680eefcd31788fe2a0194e0ab')
    x=pd.read_csv(panel,low_memory=False).sort_values(['code','year','stage'])
    k=['code','year']
    assert len(x)==217*27*4 and not x.duplicated(k+['stage']).any()
    f=x[x.stage=='upper'].copy()
    for file in ['consumption','finance']:
        f=f.merge(pd.read_csv(D/'data'/f'{file}.csv.gz'),how='left',on=k,validate='1:1')
    f=f.set_index(k)
    assert f.index.equals(pd.MultiIndex.from_product([sorted(x.code.unique()),range(1998,2025)],names=k))
    assert f.groupby('code').fold.nunique().eq(1).all()
    def at(a,t): return a.groupby(level='code').shift(-t)
    def delta(a,t=-1,d=3): return at(a,t)-at(a,t-d)
    def growth(a,t=-1,d=3): return 100*delta(log(a),t,d)
    w={'fold':f.fold,'region':f.region,'income':at(log(f.income),-1),'incgrow':growth(f.income),
       'g':growth(f.cons_pc),'g1':growth(f.cons_pc,-1,1),'future':growth(f.cons_pc,3),
       'secondary_budget':growth(f.real_total/f.population.where(f.population>0)),
       'aid':delta(np.arcsinh(f.usd_million_2024*1e6/f.population.where(f.population>0))),
       'law':delta(f.duration.where(f.duration>0))}
    for t in [1,2]:
        w['boost'+str(t)]=growth(f.b_educ/f.deflator_wdi/f.population.where(f.population>0),-t)
    for s in levels:
        z=x[x.stage==s].set_index(k)
        assert z.index.equals(f.index)
        p=s+'_'
        for name in ['roll','staff','age']:
            r=z[name].where(z[name]>0)
            w[p+name]=growth(r)
            w[p+'next_'+name]=growth(r,3)
            w[p+name+'_0']=at(r,0)
            w[p+name+'_3']=at(r,3)
        w[p+'density']=at(log(z.staff)-log(z.age),-1)
        ratio=100*z['roll'].where(z['roll']>0)/z.age.where(z.age>0)
        w[p+'ratio']=at(ratio,-1)
        w[p+'previous']=delta(ratio)
        w[p+'change']=delta(ratio,3)
        w[p+'clean']=np.logical_and.reduce([at(z.clean,t).eq(1) for t in [-4,-1,0,3]])
    a=pd.DataFrame(w).reset_index().query('2002<=year<=2021').reset_index(drop=True)
    a['core']=a[['income','incgrow','g']].notna().all(axis=1)
    for s in levels:
        a[s+'_prior']=a[[s+'_roll',s+'_age',s+'_ratio']].notna().all(axis=1)
        a[s+'_later']=a[[s+'_next_roll',s+'_next_age']].notna().all(axis=1)
        a[s+'_teachers']=a[[s+'_staff',s+'_density']].notna().all(axis=1)
        a[s+'_ok']=a.core & a[s+'_prior'] & a[s+'_later']
    a['pair']=a.upper_ok & a.lower_ok
    a['all4']=a[[s+'_ok' for s in levels]].all(axis=1)
    assert not np.isinf(a.select_dtypes('number')).any().any()
    return a

def peer(x,f,field,allow_fallback):
    """Cross-country averages at a common historical date, excluding self and test countries."""
    v=x[field].where(x.fold.ne(f))
    def avg(keys):
        g=v.groupby(keys)
        n=g.transform('count')-v.notna().astype(int)
        return (g.transform('sum')-v.fillna(0))/n.where(n>=3)
    regional=avg([x.region,x.year])
    if not allow_fallback:return regional.to_numpy()
    return regional.fillna(avg([x.year])).to_numpy(),regional.isna().to_numpy().astype(float)
def structural(x,save):
    keys=['code','year','region','fold','core','pair','all4','g','g1','incgrow','future','secondary_budget','aid','boost1','boost2']
    idx=x[keys+[s+'_'+a for s in levels for a in ['prior','later','ok','teachers','clean']]].copy()
    idx['period']=np.select([idx.year<2012,idx.year<2017],['2002–11','2012–16'],'2017–21')
    idx['consumption']=idx.g.notna()
    idx['contraction']=idx.g.lt(0)
    idx['income']=idx.incgrow.notna()
    idx['both_prior']=x.core&x.lower_prior&x.upper_prior
    idx['both_prior_contraction']=idx.both_prior&idx.contraction
    idx['both_contraction']=idx.pair&idx.contraction
    save('eligibility',idx)
    cols=idx.select_dtypes('bool').columns
    save('coverage',idx.groupby(['period','region'])[list(cols)].sum().join(idx.groupby(['period','region']).size().rename('origins')).reset_index())
    q=x[x.year>=2012].copy()
    cases=[]; metrics=[]; funds=[]
    def state(v):return np.select([v>=3,v<=-3],['rise','fall'],'pause')
    for s in levels:
        for subset in ['own','all4']+(['pair'] if s in pair else []):
            m=q[q[s+'_ok'] if subset=='own' else q[subset]]
            fields=['next_roll','next_age','next_staff','change','previous','roll','staff','age','ratio','roll_0','roll_3','age_0','age_3','staff_0','staff_3']
            b=m[['code','year','g']].copy()
            b[fields]=m[[s+'_'+n for n in fields]]
            b['stage']=s;b['sample']=subset;b['contraction']=b.g<0
            b['prior']=state(b.previous);b['next']=state(b.change)
            for key in ['roll','staff']:
                z=b['next_'+key]
                b[key+'_sign']=np.select([z.isna(),z>0,z<0],['missing','up','down'],'unchanged')
            cases.append(b)
            for flag,u in b.groupby('contraction'):
                for key in ['next_roll','next_age','next_staff','change','roll','age','staff']:
                    v=u.groupby('code')[key].mean().dropna()
                    metrics.append([s,subset,flag,key,u[key].count(),len(v),v.mean()])
    z=pd.concat(cases,ignore_index=True)
    save('descriptive_rows',z)
    save('changes',pd.DataFrame(metrics,columns=['stage','sample','contraction','measure','origins','systems','equal_country_mean']))
    for name,a,b,va,vb in [('transitions','prior','next',['fall','pause','rise'],['fall','pause','rise']),
                           ('signs','roll_sign','staff_sign',['up','unchanged','down'],['up','unchanged','down','missing'])]:
        out=[]
        for key,h in z.groupby(['stage','sample','contraction']):
            for i in va:
                for j in vb:
                    m=h[(h[a]==i)&(h[b]==j)]
                    out.append([*key,i,j,len(m),m.code.nunique()])
        save(name,pd.DataFrame(out,columns=['stage','sample','contraction',a,b,'origins','systems']))
    for term in ['boost1','boost2']:
        for status in [False,True]:
            y=q[q.pair&q[term].notna()&q.g.lt(0).eq(status)].copy()
            y['difference']=y.upper_next_roll-y.lower_next_roll
            m=y.groupby('code')[[term,'g','upper_next_roll','lower_next_roll','difference']].mean()
            funds.append([term,status,len(y),len(m),*m.mean()])
    save('boost',pd.DataFrame(funds,columns=['exposure','contraction','origins','systems','budget','consumption','upper','lower','difference']))
