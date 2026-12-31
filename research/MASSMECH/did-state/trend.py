from pathlib import Path
import pandas as pd,numpy as np
from scipy.stats import binomtest,t as student,false_discovery_control
R=Path('/Users/treymenefee/code/atlas-wt-massmech-dec30/research/MASSMECH')
out=Path('state')
out.mkdir(exist_ok=True)
h=pd.read_csv(R.parent/'overnight-research-2026-12-23/global-history-dec26/historical_cells.csv')
v=pd.read_csv('state_vdem.csv').rename(columns={'country_text_id':'code','v3ststatag':'agency','v3stcensus':'census','v2strenadm_osp':'salary','v2stcritrecadm_osp':'merit','v2clrspct_osp':'impartial','v2stfisccap_osp':'revenue_type','v2x_pubcorr':'corruption'})
a=v.set_index(['code','year']).sort_index()
for k in ['agency','census']:
    a[k+'_first']=a[k].where(a[k]==1).groupby(level=0).transform(lambda x:x.index.get_level_values(1).to_series(index=x.index).where(x.notna()).min())
a['census_recent']=a.groupby(level=0).census.transform(lambda x:x.rolling(10,min_periods=10).max())
a['agency_durable']=a.groupby(level=0).agency.transform(lambda x:x.rolling(10,min_periods=10).min())
a['salary_high']=a.salary.ge(3).where(a.salary.notna()).astype(float)
a['merit_high']=a.merit.ge(3).where(a.merit.notna()).astype(float)
a['administration']=(a.salary+a.merit+a.impartial)/3
a['tax_mix']=a.revenue_type
a['first_record']=a.reset_index().groupby('code').year.min().reindex(a.index.get_level_values(0)).values
a=a.reset_index()
gdp=pd.read_csv(Path.home()/'overnight-research-local/historical/anchors/gdp-per-capita-maddison-project-database-2026-12-23.csv').rename(columns={'Code':'code','Year':'year','GDP per capita':'income'}).dropna(subset=['code','income'])
gdp=gdp[['code','year','income']]
gdp['log_income']=np.log(gdp.income)
h=h.merge(a,on=['code','year'],how='left',validate='many_to_one').merge(gdp,on=['code','year'],how='left',validate='many_to_one')
h.to_csv(out/'historical_panel.csv.gz',index=False)
def ordering():
    rows=[]
    for level in ['pri','sec']:
        for cutoff in [25,50,75,90]:
            for version in ['all','named','named_pair']:
                for code,q in h[h.stage.eq(level)].groupby('code'):
                    q=q.sort_values('year')
                    if version!='all':q=q[q.named]
                    q=q.dropna(subset=['enrolment'])
                    if len(q)<2:continue
                    # Bound the first sustained threshold crossing using the last lower observation.
                    high=q.enrolment.ge(cutoff)
                    start=high & high.shift(-1,fill_value=False)
                    if not start.any():continue
                    z=q[start].iloc[0]
                    below=q[(q.year<z.year)&q.enrolment.lt(cutoff)]
                    if below.empty:continue
                    prev=below.iloc[-1]
                    if version=='named_pair' and int(z.year-prev.year)!=5:continue
                    raw=a[a.code.eq(code)].sort_values('year')
                    for k in ['agency','census']:
                        e=raw.dropna(subset=[k])
                        e=e[e[k].eq(1)]
                        if e.empty:continue
                        first=int(e.year.iloc[0])
                        start_state=int(raw.loc[raw[k].notna(),'year'].min())
                        censored=(first==start_state)
                        order='state already present' if first<=prev.year else 'school first' if first>z.year and start_state<=prev.year else 'uncertain'
                        if first>z.year and start_state>prev.year:order='uncertain'
                        rows.append(dict(code=code,stage=level,threshold=cutoff,source=version,agency=k,state_date=first,state_first_observation=start_state,state_left_censored=censored,lower=int(prev.year),upper=int(z.year),order=order,school_before=prev.enrolment,school_after=z.enrolment))
    d=pd.DataFrame(rows)
    d.to_csv(out/'order_cases.csv',index=False)
    table=d.groupby(['stage','threshold','source','agency','order']).size().unstack(fill_value=0)
    table.to_csv(out/'ordering.csv')
    print(table.reset_index().query("threshold==50").to_string(index=False))
    print('late cases')
    print(d.query("stage=='pri' and threshold==50 and source=='named' and agency=='agency' and order=='school first'")[['code','lower','upper','state_date']].to_string(index=False))
def summarize(z,k,stage,method,period):
    z=z.dropna(subset=['treated','pre','post']).copy()
    if method=='region':z=z.dropna(subset=['region'])
    keys=['year','region'] if method=='region' else ['year']
    if method=='matched':
        z=z.dropna(subset=['income','baseline','trend'])
        pairs=[]
        for year,g in z.groupby('year'):
            a=g[g.treated==1]
            b=g[g.treated==0]
            if a.empty or b.empty:continue
            delta=a[['income','baseline','trend']].to_numpy()[:,None,:]-b[['income','baseline','trend']].to_numpy()[None,:,:]
            limits=np.array([.7,20,.8])
            dist=((delta/limits)**2).sum(-1)
            dist[np.any(np.abs(delta)>limits,axis=2)]=np.inf
            ix=dist.argmin(axis=1)
            ok=np.isfinite(dist.min(axis=1))
            a=a[ok].copy()
            b=b.iloc[ix[ok]].copy()
            a['key']=a.code+'_'+str(year)
            b['key']=a.key.to_numpy()
            pairs.extend([a,b])
        if not pairs:return
        z=pd.concat(pairs)
        keys=['key']
    z=z[z.groupby(keys).treated.transform('nunique')==2]
    e=z[z.treated==1].copy()
    c=z[z.treated==0].copy()
    n=e.code.nunique()
    m=c.code.nunique()
    if min(n,m)<5:return
    e['w']=1/n/e.groupby('code').code.transform('size')
    c['w']=c.set_index(keys).index.map(e.groupby(keys).w.sum())/c.groupby(keys).code.transform('size')
    assert np.isclose(c.w.sum(),1)
    result=dict(stage=stage,outcome=k,method=method,period=period,treated=n,controls=m,events=len(e),comparisons=len(c))
    for a0 in ['pre','post','earlier','during','baseline']:
        if a0 in z and z[a0].notna().all():
            result[a0+'_gap']=e[a0]@e.w-c[a0]@c.w
            result[a0+'_treatment']=e[a0]@e.w
            result[a0+'_comparison']=c[a0]@c.w
    for label,pre,post in [('did','pre','post'),('placebo','earlier','pre')]:
        if pre not in z or z[pre].isna().any():continue
        d=result[post+'_gap']-result[pre+'_gap']
        ref=c.assign(delta=c[post]-c[pre]).groupby(keys).delta.mean()
        e['score']=e.w*(e[post]-e[pre]-e.set_index(keys).index.map(ref)-d)
        c['score']=-c.w*(c[post]-c[pre]-c.set_index(keys).index.map(ref))
        scores=pd.concat([e,c]).groupby('code').score.sum()
        se=np.sqrt((scores**2).sum()*len(scores)/(len(scores)-1))
        result[label]=d
        if min(n,m)>=8 and se>1e-12:
            q=student.ppf(.975,min(n,m)-1)
            result[label+'_lo']=d-q*se
            result[label+'_hi']=d+q*se
            result[label+'_p']=2*student.sf(abs(d/se),min(n,m)-1)
    return result
def histories():
    rows=[]
    for stage in ['pri','sec']:
        w=h[h.stage==stage].sort_values(['code','year']).copy()
        g=w.groupby('code')
        for years in [5,10]:
            stride=years//5
            def lag(k,j):return g[k].shift(-stride*j)
            change=lag('enrolment',1)-w.enrolment
            for named in [False,True]:
                ok=w.enrolment.notna()&lag('enrolment',1).notna()
                if named:ok&=w.named&lag('named',1).eq(True)
                for threshold in [5,10]:
                    base=w[['code','year','region']].copy()
                    base['treated']=np.select([change>=threshold,change<=0],[1,0],np.nan)
                    base['income']=w.log_income
                    base['baseline']=w.enrolment
                    for k in ['salary','merit','impartial','tax_mix','administration','census_recent','agency','corruption','v2cltrnslw_osp']:
                        base['pre']=w[k]-lag(k,-1)
                        base['post']=lag(k,2)-lag(k,1)
                        base['during']=lag(k,1)-w[k]
                        base['earlier']=lag(k,-1)-lag(k,-2)
                        base['trend']=base.pre
                        for period,dates in [('all',w.year>=1850),('before 1950',w.year+2*years<=1950),('after 1950',w.year>=1950)]:
                            for mode in ['year','region','matched']:
                                z=base[ok&dates].dropna(subset=['earlier']).copy()
                                res=summarize(z,k,stage,mode,period)
                                if res:rows.append(dict(res,horizon=years,threshold=threshold,named=named,direction='school first'))
            for k in ['salary','merit','impartial','tax_mix','administration','agency','census_recent']:
                z=w[['code','year','region']].copy()
                ch=lag(k,1)-w[k]
                z['treated']=np.select([ch>.1,ch<=0],[1,0],np.nan)
                z['income']=w.log_income
                z['baseline']=w.enrolment
                z['pre']=w.enrolment-lag('enrolment',-1)
                z['post']=lag('enrolment',2)-lag('enrolment',1)
                z['during']=change
                z['earlier']=lag('enrolment',-1)-lag('enrolment',-2)
                z['trend']=w[k]-lag(k,-1)
                for scope in [False,True]:
                    ok=w.year>=1850
                    if scope:
                        for j in [-1,0,1,2]:ok&=lag('named',j).eq(True)
                    for mode in ['year','region','matched']:
                        res=summarize(z[ok],k,stage,mode,'all')
                        if res:rows.append(dict(res,horizon=years,threshold=.1,named=scope,direction='state first'))
    df=pd.DataFrame(rows)
    prob=df.did_p.fillna(1).to_numpy()
    ix=np.argsort(prob)
    df['holm']=np.minimum(1,np.maximum.accumulate(prob[ix]*np.arange(len(prob),0,-1)))[np.argsort(ix)]
    df['by']=false_discovery_control(prob,method='by')
    df.to_csv(out/'complete_trends.csv',index=False)
    print('historical',len(df),df.did_p.count(),sum(df.holm<.05),sum(df.by<.05))
    print(df.query("stage=='pri' and direction=='school first' and horizon==10 and threshold==10 and method=='year' and period=='all' and named==True")[['outcome','treated','controls','pre_gap','post_gap','did','did_lo','did_hi','placebo','holm']].round(3).to_string(index=False))
if __name__=='__main__':
    ordering()
    histories()
