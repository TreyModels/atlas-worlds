from data import *
from scipy.stats import spearmanr
def benchmark():
    s=pd.read_csv(root.parent/'youth-global'/'age_series.csv.gz')
    s=s[s.code.ne('USA')&s.year.lt(2019)].dropna(subset=['u_20_24','u_adult','u_25_29','u_15_19'])
    s=s.drop_duplicates(['code','year'],keep=False).set_index(['code','year'])
    s['gap']=s.u_20_24-s.u_adult
    s['gap25']=s.u_20_24-s.u_25_29
    s=s.join(base[['upper_completion','college','wage','income']]).reset_index()
    rows=[]
    for name,x in [('all',s),('at_least_5',s[s.groupby('code').code.transform('size')>=5]),
                   ('completion_below_25',s[s.upper_completion.lt(25)]),
                   ('tertiary_below_10',s[s.college.lt(10)]),('wage_below_25',s[s.wage.lt(25)]),
                   ('low_both',s[s.upper_completion.lt(25)&s.college.lt(10)]),
                   ('low_both_wage',s[s.upper_completion.lt(25)&s.college.lt(10)&s.wage.lt(25)]),
                   ('low_income',s[s.income.eq('Low income countries')])]:
        for key in ['gap','gap25']:
            g=x.groupby('code')[key]
            rows.append(dict(scope=name,measure=key,countries=g.ngroups,windows=len(x),
                             positive_median=g.median().gt(0).sum(),all_positive=g.min().gt(0).sum(),
                             median=g.median().median(),share=(g.apply(lambda a:a.gt(0).mean())).mean()))
    pd.DataFrame(rows).to_csv(root/'baseline.csv',index=False,float_format='%.8g')
    print(pd.DataFrame(rows).round(2).to_string(index=False))
def wider():
    x=history(h=4)
    x=x[x.year.eq(2019)&x.during_GDP.gt(0)].dropna(subset=['during_youth','during_upper','during_college']).copy()
    assert len(x)==76
    d=pd.read_csv(root/'degree.csv').pivot(index='code',columns='year',values='degree_rate')
    x['degree']=x.code.map(d[2023]-d[2019])
    x['completion']=x.during_upper_completion
    x['wage_share']=x.during_wage
    a=economy.wage_jobs_est_per_working_age.unstack()
    x['paid_per_adult']=x.code.map((a[2023]-a[2019])/10)
    rows=[]
    for scope,z in [('all',x),('without_china',x[x.code.ne('CHN')]),('without_mongolia_china',x[~x.code.isin(['MNG','CHN'])]),
                    ('fall',x[x.during_adult_jobs.lt(0)]),('rise',x[x.during_adult_jobs.gt(0)])]:
        for signal in ['degree','completion','wage_share','paid_per_adult']:
            for y in ['during_youth','during_gap_u']:
                q=z.dropna(subset=[signal,y])
                r=spearmanr(q[signal],q[y])
                rows.append(dict(scope=scope,signal=signal,outcome=y,countries=len(q),rho=r.statistic,p=r.pvalue))
    pd.DataFrame(rows).to_csv(root/'wider.csv',index=False,float_format='%.8g')
    print(pd.DataFrame(rows).query("outcome=='during_youth'").round(3).to_string(index=False))
if __name__=='__main__':
    benchmark()
    wider()
