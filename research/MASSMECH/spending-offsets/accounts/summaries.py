"""Produce the frozen summaries plus explicitly labelled quality checks."""
from pathlib import Path
import hashlib
import numpy as np
import pandas as pd
D=Path(__file__).resolve().parent
assert hashlib.sha256((D/'quality_protocol.md').read_bytes()).hexdigest()==(D/'quality.sha256').read_text().split()[0]
def save(d,n):
    pd.DataFrame(d).to_csv(D/(n+'.csv'),index=False,float_format='%.11g')
key=['code','year','stage']
source=pd.read_csv(D/'oecd_input.csv').merge(pd.read_csv(D/'source_audit.csv'),on=key)
source['valid_payers']=source[['flag_g','flag_h']].eq('A').all(axis=1)&source[['g','h']].gt(0).all(axis=1)
source['valid_total']=source.valid_payers&source.flag_z.eq('A')&source.z.gt(0)
source['valid_account']=source.valid_total&(source.g+source.h<=source.z+1.5)&~source.all_outside.eq(True)&~source.private_outside.eq(True)
source['fully_checked']=source.valid_account&source.all_outside.eq(False)&source.private_outside.eq(False)
m={(a.code,a.year,a.stage):a for a in source.itertuples()}
def quality(d):
    def available(c,start,end,s,col,whole=True):
        years=range(start,end+1) if whole else [start,end]
        return all(getattr(m.get((c,y,s)),col,False) for y in years)
    for k,col,whole in [('unbroken','valid_payers',True),('accounts','valid_account',False),
                        ('strict','valid_account',True),('complete','fully_checked',False),
                        ('total_path','valid_total',True)]:
        d[k]=[available(v.code,v.start,v.end,v.stage,col,whole) for v in d.itertuples()]
    d['complete']&=d.total_path
    d['allfunds']=d.totalgrowth.notna()
    for k in ['unbroken','strict','allfunds','accounts','complete']:
        d[k+'_three']=d.groupby(['code','start','end'])[k].transform('sum').eq(3)
    return d
rng=np.random.default_rng(20261229)
rows=[]
def med(x):
    return x.dropna().median() if x.notna().any() else np.nan
def summary(x,kind,frame,level):
    x=x[x.stage==level]
    for cond,a in [('cut',x[x.dg<0]),('noncut',x[x.dg>=0])]:
        rates=a.status.eq('full').groupby(a.code).mean().to_numpy()
        lo=hi=np.nan
        if cond=='cut' and len(rates)>=10:
            lo,hi=np.quantile(rng.choice(rates,size=(10000,len(rates))).mean(axis=1),[.025,.975])
        q=dict(source=kind,sample=frame,stage=level,condition=cond,windows=len(a),
            countries=a.code.nunique(),household_up=(a.dh>0).sum(),none=(a.status=='none').sum(),
            partial=(a.status=='partial').sum(),full=(a.status=='full').sum(),subtotal_up=(a.dsub>0).sum(),
            subtotal_median_growth=med(a.subgrowth),offset_median=med(a.offset),
            equal_country_full=np.mean(rates) if len(rates) and cond=='cut' else np.nan,
            lo=lo,hi=hi)
        z=a.dropna(subset=['totalgrowth']) if 'totalgrowth' in a else pd.DataFrame()
        if kind!='uis':
            q.update(total_observed=len(z),total_countries=z.code.nunique(),total_up=z.totalgrowth.gt(0).sum(),
                total_median_growth=med(z.totalgrowth),subtotal_up_with_total=z.subgrowth.gt(0).sum(),
                total_up_without_full=z.loc[z.status.ne('full'),'totalgrowth'].gt(0).sum())
        rows.append(q)
def report(d,kind,name):
    for level in ['primary','secondary','tertiary']:
        summary(d,kind,name,level)
panels={}
for kind in ['oecd','national','uis']:
    p=pd.read_csv(D/(kind+'_panel.csv'))
    e=pd.read_csv(D/(kind+'_events.csv'))
    a=pd.read_csv(D/(kind+'_same_dates.csv'))
    if kind!='uis':
        p=quality(p)
        e=quality(e)
        a=quality(a)
        for d,k in [(p,'broad'),(e,'events'),(a,'same_dates')]:
            save(d[['code','stage','start','end','pair','total_recorded','inconsistent','unbroken','accounts',
                'strict','complete','total_path','allfunds','unbroken_three','strict_three','allfunds_three','accounts_three','complete_three']],kind+'_quality_'+k)
    panels[kind]=p
    x=p[p.pair]
    report(x,kind,'broad')
    report(x[x.balanced],kind,'balanced')
    report(x[x.unflagged],kind,'unflagged')
    report(x[x.separate],kind,'disjoint')
    report(x[(x.ggrowth<=-5)|(x.ggrowth>=0)],kind,'at_least_5pct')
    for window in ['after','end','during']:
        y=e[(e.period==window)&e.pair]
        report(y,kind,window)
        report(y[y.prior_pair],kind,window+'_prior_pair')
    report(a[a.balanced],kind,'event_dates_three')
    report(a[a.balanced&a.prior_pair],kind,'prior_dates_three')
    if kind!='uis':
        for k in ['allfunds','allfunds_three','unbroken_three','accounts','accounts_three','strict_three','complete','complete_three']:
            report(x[x[k]],kind,k)
        report(x[(x.g_round_sensitive==False)&(x.h_round_sensitive==False)&(x.sum_round_sensitive==False)],kind,'rounding')
        report(e[(e.period=='after')&e.accounts],kind,'after_accounts')
        report(a[a.allfunds_three],kind,'event_allfunds_three')
    if kind!='uis':
        direct=[]
        for frame,b in [('broad',p[p.total_recorded]),('after',e[e.total_recorded&(e.period=='after')])]:
            for k,c in b.groupby('stage'):
                direct.append(dict(frame=frame,stage=k,n=len(c),countries=c.code.nunique(),total_up=c.total_only_growth.gt(0).sum(),
                                   paired=c.pair.sum(),inconsistent=c.inconsistent.sum()))
        save(direct,kind+'_total_availability')
save(rows,'summary')
idx=['code','stage','start','end']
joint=pd.concat({k:d[d.pair].set_index(idx).ggrowth for k,d in panels.items()},axis=1,join='inner').reset_index()
save(joint,'intersections')
bal=pd.DataFrame(rows)
print(bal[(bal.condition=='cut')&(bal['sample'].isin(['broad','allfunds_three','balanced','accounts_three','strict_three','complete']))][['source','sample','stage','windows','countries','household_up','partial','full','subtotal_up','total_observed','total_up']].to_string(index=False))
