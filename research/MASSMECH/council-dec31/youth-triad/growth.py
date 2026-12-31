"""Compare economic growth with and without rising employment in the same country."""
from triad import *
from scipy.stats import t

def groups(d,scope):
    z=d[d.during_GDP.gt(0)&d.during_adult_jobs.ne(0)].copy()
    z['fall']=z.during_adult_jobs.lt(0)
    z=z[z.groupby('code').fall.transform('nunique').eq(2)].copy()
    if z.code.nunique()<10:return []
    cols=['during_GDP','during_adult_jobs','during_youth','during_adult','during_gap_u','during_employed',
          'during_participation','during_upper','during_college','later_youth','later_upper','later_college',
          'prior_youth','prior_upper','prior_college']
    z=z.dropna(subset=cols+['b_'+f for f in core+sizes]+['during_'+f for f in sizes]+['region'])
    z=z[z.groupby('code').fall.transform('nunique').eq(2)].copy()
    if z.code.nunique()<10:return []
    if scope=='all':
        z.to_csv(root/'windows.csv.gz',columns=['code','year','fall']+cols,index=False,compression={'method':'gzip','mtime':0},float_format='%.9g')
    g=z.groupby(['code','fall'])[cols].mean().unstack()
    a=g.xs(True,axis=1,level=1)
    b=g.xs(False,axis=1,level=1)
    z['predictor']=z.fall.astype(float)
    controls=['b_'+v for v in core+sizes]+['during_'+v for v in sizes]+['during_GDP']
    rows=[]
    for c in cols:
        diff=a[c]-b[c]
        k=len(diff)
        m=t.ppf(.975,k-1)*diff.std()/np.sqrt(k)
        r=dict(scope=scope,measure=c,countries=k,windows=len(z),fall=a[c].mean(),rise=b[c].mean(),
               difference=diff.mean(),low=diff.mean()-m,high=diff.mean()+m)
        if c not in ['during_GDP','during_adult_jobs']:
            result=estimate(z,['predictor'],[c],controls)
            if result:
                r.update({'adj_'+name:result[0][name] for name in ['estimate','low','high','p']})
        rows.append(r)
    return rows

def compare_china():
    rows=[]
    for source in ['wdi','direct']:
        data=history(h=4,direct=source=='direct')
        z=data[data.year.eq(2019)].dropna(subset=['during_GDP','during_adult_jobs','during_youth','during_upper','during_college'])
        for name,x in [('all',z),('growing',z[z.during_GDP>0]),
                       ('jobs_fell',z[(z.during_GDP>0)&(z.during_adult_jobs<0)]),
                       ('LMIC',z[z.income.ne('High income countries')])]:
            c=x[x.code.eq('CHN')].iloc[0]
            r=dict(source=source,group=name,countries=len(x))
            for field in ['GDP','adult_jobs','youth','upper','college']:
                v=x['during_'+field]
                r[field+'_china']=c['during_'+field]
                r[field+'_median']=v.median()
                r[field+'_rank']=(v>c['during_'+field]).sum()+1
            rows.append(r)
    pd.DataFrame(rows).to_csv(root/'china_peers.csv',index=False,float_format='%.8g')

if __name__=='__main__':
    x=history()
    rows=[]
    for scope,z in [('all',x),('LMIC',x[x.income.ne('High income countries')]),('survey',history(observed=True)),
                    ('direct',history(direct=True)),('pre2020',x[x.year<=2013]),('gap',history(gap=1)),('spaced',x[x.year.mod(6).eq(0)]),('no_china',x[x.code.ne('CHN')])]:
        rows+=groups(z,scope)
    d=pd.DataFrame(rows)
    for _,v in d.groupby('scope'):
        ix=v[v.measure.isin(['during_youth','during_upper','during_college','later_youth','later_upper','later_college'])].index
        d.loc[ix,'holm']=adjust(d.loc[ix].assign(p=d.loc[ix,'adj_p'])).holm
    d.to_csv(root/'growth.csv',index=False,float_format='%.8g')
    compare_china()
    print(d.query("scope=='all'").round(3).to_string(index=False))
