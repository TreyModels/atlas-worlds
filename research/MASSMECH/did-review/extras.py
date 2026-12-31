from run268 import *
def compare(i,z,label,unit='pp',kind='growth',note='',modes=['year']):
    for mode in modes:test(i,label,z,unit,method=mode,kind=kind,note=note)
def temporal(i,f,x,ys,step,sign=1,cut=0,horizon=1):
    f=f.sort_values(['code','year'])
    g=f.groupby('code')
    z=f[['code','year']].copy()
    z['arm']=arm((g[x].shift(-1)-f[x]).to_numpy(),cut,sign)
    for y in ys:
        z['pre']=f[y]-g[y].shift(1)
        z['mid']=g[y].shift(-1)-f[y]
        z['post']=g[y].shift(-1-horizon)-g[y].shift(-1)
        valid=(g.year.shift(1)==f.year-step)&(g.year.shift(-1)==f.year+step)&(g.year.shift(-1-horizon)==f.year+step*(1+horizon))
        compare(i,z[valid],x+' → '+y+' '+str(step*horizon)+'y', 'log' if y.startswith('log_') else 'pp')
def long_term():
    fiscal=pd.read_csv(R/'surplus-motor/fiscal/annual.csv.gz')
    fiscal['log_tax_pc']=100*np.log((fiscal.income*fiscal.tax_share).where(fiscal.tax_share>0))
    fiscal['log_income']=100*np.log(fiscal.income.where(fiscal.income>0))
    d=p.rename(columns={'country':'code'}).merge(fiscal[['code','year','log_tax_pc','log_income']],on=['code','year'],how='left')
    for j,st in enumerate(['primary','upper','tertiary']):
        for n0 in [5,10,15,20,25]:
            z=d[['code','year']].copy()
            grp=d.groupby('code')
            x=st+'_gross'
            z['arm']=arm((grp[x].shift(-3)-d[x]).to_numpy(),3)
            for y in ['log_tax_pc','tax_share','log_income','admin','productivity']:
                z['pre']=d[y]-grp[y].shift(3)
                z['post']=(grp[y].shift(-3-n0)-grp[y].shift(-3))*3/n0
                compare(79+j,z,x+' → '+y+' '+str(n0)+'y', 'log' if y.startswith('log') else 'pp',note='Later growth scaled to three years. Tax per person proxy equals income times tax share.')
    f=pd.read_csv(C/'sector_dates/levels.csv')
    f['log_nonfarm_output_ratio']=100*np.log(f.q_ratio)
    f['log_nonfarm_job_ratio']=100*np.log(f.e_ratio)
    for n0 in [1,2]:
        temporal(117,f,'q',['school','e'],5,horizon=n0)
        temporal(116,f,'e',['school','q'],5,horizon=n0)
        temporal(124,f,'school',['e','q','v'],5,horizon=n0)
    z=f[['code','year']].copy()
    g=f.groupby('code')
    rise=g.q.shift(-1)-f.q
    jobs=g.e.shift(-1)-f.e
    z['arm']=flag((rise>0)&(jobs<=0),(rise>0)&(jobs>0))
    z['pre']=f.school-g.school.shift(1)
    z['post']=g.school.shift(-2)-g.school.shift(-1)
    compare(117,z,'Nonfarm output without nonfarm job growth → schooling','years')
def birth():
    d=pd.read_csv(C/'birth_clock/calendar.csv')
    births=pd.read_csv(R/'eight-studies/04/data/births.csv')
    births['log_births']=100*np.log(births.Births.where(births.Births>0))
    for j,st in enumerate(stages[:3],1):
        h=d[d.stage==j].copy()
        h=h.merge(p.drop(columns="duration").rename(columns={"country":"code"}),on=["code","year"])
        h['log_cohort']=100*np.log(h.prior.where(h.prior>0))
        h['log_residents']=100*np.log(h.residents.where(h.residents>0))
        h['log_pupils']=h[st+'_pupils']
        h['log_staff']=h[st+'_teachers']
        h['log_density']=h[st+'_teachers_per_child']
        h['log_repeaters']=h.primary_repeater_count if j==1 else np.nan
        h['log_grade1']=h.primary_grade1_size if j==1 else h.lower_general_grade1_size if j==2 else np.nan
        h=h.sort_values(['code','year'])
        g=h.groupby('code')
        stable=g.duration.transform(lambda v:v.rolling(10).std().shift(-6).eq(0))&g.entry.transform(lambda v:v.rolling(10).std().shift(-6).eq(0))
        z=h[['code','year','region']].copy()
        z['arm']=arm((g.log_cohort.shift(-3)-h.log_cohort).to_numpy())
        for y in ['log_pupils','log_staff','log_density','log_residents','log_grade1','log_repeaters']:
            z['pre']=h[y]-g[y].shift(3)
            z['mid']=g[y].shift(-3)-h[y]
            z['post']=g[y].shift(-6)-g[y].shift(-3)
            compare(22 if j==1 else 23,z[stable],st+' birth cohort → '+y,'log')
            if y=='log_grade1':compare(26,z[stable],st+' birth cohort → '+y,'log',note='Enrolment proxy, not late entry')
        z['arm']=flag((g.log_residents.shift(-3)-h.log_residents)>0,(g.log_residents.shift(-3)-h.log_residents)<0)
        z['pre']=h.log_residents-h.log_cohort
        z['post']=g.log_residents.shift(-3)-g.log_cohort.shift(-3)
        compare(30,z[stable],st+' population vs expected birth counts','log',kind='during',note='Residual includes survival and coverage, not identified migration')
        f=p[['country','year','fertility','region',st+'_age']].rename(columns={'country':'code',st+'_age':'age'})
        g=f.groupby('code')
        x=g.fertility.shift(-3)-f.fertility
        first=(x<-.3)&(g.fertility.shift(-6)<f.fertility)
        old=first.groupby(f.code).cummax().groupby(f.code).shift(1,fill_value=False)
        z=f[['code','year','region']].copy()
        z['arm']=flag(first&~old,(x>=0)&~old&g.fertility.shift(-6).notna())
        z['pre']=f.age-g.age.shift(3)
        for lag in [5,10,15,20]:
            z['post']=g.age.shift(-3-lag)-g.age.shift(-lag)
            compare(25,z,st+' age population '+str(lag)+'y after fertility fall','log',note='First observed sustained decline of >0.3 births, not historical onset')
    z=p[['country','year']].rename(columns={'country':'code'})
    x=lvl('primary_age')-lvl('population')
    change=shift(x,3)-x
    z['arm']=arm(change,sign=-1)
    for y in ['primary_teachers','primary_budget_pc','education_share']:
        z['pre']=col(y,before)
        z['post']=col(y,after)
        compare(29,z,'Primary-age share decline → '+y,u[y],note='School-age share only, not full dependency ratio')
def accounts():
    f=pd.read_csv(R/'spending-offsets/accounts/balanced_dates.csv')
    f=f[f.unflagged&f.pair&~f.inconsistent].copy()
    f=f[(f.g0>0)&(f.g1>0)&(f.h0>0)&(f.h1>0)]
    for stage,g in f.groupby('stage'):
        z=g.rename(columns={'start':'year'}).copy()
        z['arm']=flag(z.g1<z.g0,z.g1>=z.g0)
        z['pre']=100*np.log(z.h0)
        z['post']=100*np.log(z.h1)
        compare(100,z,stage+' public cut → household payments','log',kind='during',modes=['period'])
        z['pre']=100*np.log(z.g0+z.h0)
        z['post']=100*np.log(z.g1+z.h1)
        compare(100,z,stage+' public cut → combined spending','log',kind='during',modes=['period'])
        z=z.merge(g[['code','start','g1','h1']].rename(columns={'start':'end','g1':'g2','h1':'h2'}),on=['code','end'])
        z['arm']=flag((z.g1<z.g0)&(z.g2>z.g1),(z.g1<z.g0)&(z.g2<=z.g1))
        z['pre']=100*np.log(z.h1/z.h0)
        z['post']=100*np.log(z.h2/z.h1)
        compare(103,z,stage+' recovery vs continuing cuts','log')
    for i,x,y in [(101,'primary','secondary'),(102,'secondary','tertiary')]:
        z=f[f.stage.isin([x,y])].pivot_table(index=['code','start','end'],columns='stage',values=['g0','g1','h0','h1']).dropna()
        t0=z.g1[x]<z.g0[x]
        b0=z.g1[y]<z.g0[y]
        df=z.reset_index()[['code','start','end']].copy()
        df.columns=['code','year','end']
        df['arm']=flag(t0&~b0,~t0&b0)
        df['pre']=100*np.log(z.h0[x]/z.h0[y]).values
        df['post']=100*np.log(z.h1[x]/z.h1[y]).values
        compare(i,df,x+' vs '+y+' public cut → relative household payments','log',kind='during',modes=['period'])
    z=pd.read_csv(C/'primary_aid/national.csv').rename(columns={'t':'year'})
    z['arm']=flag(z.aid1>z.aid0,z.aid1<z.aid0)
    for y in ['staff','pupils','population','density']:
        for when,k in [('before','pre'),('after','post')]:
            def growth(var):return 100*np.log(z[var+'_'+when+'1']/z[var+'_'+when+'0'])
            z[k]=growth(y) if y!='density' else growth('staff')-growth('population')
        compare(89,z,'Audited primary aid → '+y,'log')
def law():
    d=pd.read_csv('policy.csv')
    a0=p.set_index(['country','year'])
    for i,m in [(36,'comp'),(173,'comp'),(174,'free'),(175,'joint'),(176,'covered'),(177,'nine')]:
        z=d.copy()
        if m=='comp':z['arm']=flag(z.COMP_delta>0,z.policy=='stable')
        if m=='free':z['arm']=flag(z.FREE_delta>0,z.policy=='stable')
        if m=='joint':z['arm']=flag(z.policy=='joint',z.policy=='comp_only')
        if m=='covered':z['arm']=flag((z.COMP_delta>0)&(z.FREE_old>=z.COMP),(z.COMP_delta>0)&(z.FREE_old<z.COMP))
        if m=='nine':z['arm']=flag((z.COMP_old==8)&(z.COMP>=9),(z.COMP_old==8)&(z.policy=='stable'))
        for y in fields('gross')+fields('completion')+fields('teachers')+['fertility','household_gdp']:
            vals=[a0[y].reindex(pd.MultiIndex.from_arrays([z.code,z.year+k])).to_numpy() for k in [-4,-1,2]]
            z['lag']=vals[1]-vals[0]
            z['pre']=vals[1]
            z['post']=vals[2]
            z['region']=a0.region.reindex(pd.MultiIndex.from_arrays([z.code,z.year])).to_numpy()
            compare(i,z,m+' → '+y if i!=36 else 'compulsory years → '+y,u[y],kind='levels',modes=['year','region'],note='National policy change, no sex or cohort exposure' if i==36 else '')
            z['pre']=z['lag']
            z['post']=vals[2]-vals[1]
            compare(i,z,m+' → '+y,u[y])
def cohort():
    f=pd.read_csv('feedback_cohorts.csv').sort_values(['code','year'])
    g=f.groupby('code')
    for i,x,cut in [(33,'primary',50),(33,'primary',80),(34,'secondary',50),(34,'secondary',80),(35,'male_primary',50),(35,'male_secondary',50),(40,'post',3),(40,'post',2),(41,'fertility_prior',3)]:
        v=(f[x]-cut)*(1 if i<40 else -1)
        prior=v.groupby(f.code).shift(1)
        future=v.groupby(f.code).shift(-1)
        old=(v>=0).groupby(f.code).cummax().groupby(f.code).shift(1,fill_value=False)
        z=f[['code','year','region']].copy()
        z['arm']=flag((prior<0)&~old&(v>=0)&(future>=0),(prior<0)&~old&(v<0)&(future<0))
        for y in (['early','post','late','lifetime'] if i<40 else ['lower','upper']):
            z['pre']=g[y].shift(1)
            z['post']=f[y]
            z['lag']=g[y].shift(1)-g[y].shift(2)
            z['base']=z.pre
            z['income']=f.base_income
            label=x+' '+str(cut)+' → '+y
            unit='births' if i<40 else 'pp'
            compare(i,z,label,unit,kind='levels',modes=['year','region','matched'])
            z['pre']=z.lag
            z['post']=g[y].shift(-1)-f[y]
            compare(i,z,label,unit,modes=['year','region','matched'])
    for x in ['primary','secondary']:
        for y in ['early','post','late','lifetime']:
            z=f[['code','year','region']].copy()
            female=f[x]-g[x].shift(1)
            male=f['male_'+x]-g['male_'+x].shift(1)
            z['arm']=flag((female>0)&(female>male),(male>0)&(male>female))
            z['pre']=g[y].shift(1)
            z['post']=f[y]
            compare(35,z,'Female vs male '+x+' gains → '+y,'births',kind='levels',modes=['year','region'])
if __name__=='__main__':
    long_term()
    birth()
    accounts()
    law()
    cohort()
    pd.DataFrame(results).to_csv(out/'extra.csv',index=False)
    pd.DataFrame(audit).to_csv(out/'extra_support.csv',index=False)
    pd.concat(details).to_csv(out/'extra_cases.csv.gz',index=False)
    print(len(results),len(audit))
