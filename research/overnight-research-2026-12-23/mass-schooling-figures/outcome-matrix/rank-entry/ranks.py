"""Annual rank spells, strictly prior attainment, and reciprocal country-level rank tests."""
import json
from pathlib import Path
import numpy as np
import pandas as pd
from scipy.stats import spearmanr,t as student

p=Path.home()/'massification_package/massification-2026-11-20/09_relations/raw/eci_growth_proj_rankings.csv'
e=pd.read_csv(p).query('in_rankings==True').dropna(subset=['eci_rank_sitc']).rename(columns={'country_iso3_code':'code','eci_rank_sitc':'rank'})
raw=json.loads((Path.home()/'overnight-research-local/eci-correlates/NY.GDP.PCAP.KD.json').read_bytes())[1]
gdp=pd.DataFrame([(v['countryiso3code'],int(v['date']),v['value']) for v in raw if v['countryiso3code'] in set(e.code)],columns=['code','year','gdp'])
e=e.merge(gdp,on=['code','year'],how='left',validate='one_to_one')
s=pd.read_csv('stocks.csv').pivot(index=['code','year'],columns='stage',values='pct')
spells=[]; tests=[]; levels=[]; peers=[]
for metric in ['ECI','GDP']:
    a=e.copy() if metric=='ECI' else e.dropna(subset=['gdp']).copy()
    if metric=='GDP':a['rank']=a.groupby('year').gdp.rank(ascending=False,method='average')
    a['n']=a.groupby('year').code.transform('count')
    a['pct_rank']=100*(a.n-a['rank'])/(a.n-1)
    a['top']=a['rank']<=np.floor(a.n/4)
    peers.append(a[['code','year','rank','n','pct_rank','top']].assign(metric=metric))
    for code,b in a.groupby('code'):
        top=b.set_index('year').top.to_dict()
        for start in sorted(y for y in top if top[y] and not top.get(y-1,False)):
            end=start
            while top.get(end+1,False):end+=1
            obs={'metric':metric,'code':code,'start':start,'end':end,'duration':end-start+1,'observed_crossing':start-1 in top}
            for var in s.columns:
                sub=s[var].dropna()
                if code not in sub.index.get_level_values(0):continue
                z=sub.loc[code];prior=z[(z.index<start)&(z.index>=start-5)]
                if len(prior):
                    obs[var]=prior.iloc[-1];obs[var+'_date']=prior.index[-1]
                during=z[(z.index>=start)&(z.index<start+5)&(z.index<=end)]
                if len(during):obs[var+'_during']=during.iloc[0]
            spells.append(obs)
    rank=a.set_index(['code','year']).pct_rank
    for var in s.columns:
        b=pd.concat([rank.rename('rank0'),s[var].rename('school0')],axis=1).dropna()
        for y,z in b.groupby(level='year'):
            if len(z)>=10:levels.append(dict(metric=metric,stage=var,year=y,systems=len(z),rho=spearmanr(z.rank0,z.school0).statistic))
        for h in [10,15,20]:
            idx=pd.MultiIndex.from_arrays([b.index.get_level_values(0),b.index.get_level_values(1)+h])
            z=b.assign(rank1=rank.reindex(idx).to_numpy(),school1=s[var].reindex(idx).to_numpy()).dropna().reset_index()
            for direction,pred,target in [('school first','school','rank'),('rank first','rank','school')]:
                row=dict(metric=metric,stage=var,h=h,direction=direction,systems=z.code.nunique(),windows=len(z))
                tests.append(row)
                if z.code.nunique()<10:continue
                # Within each origin date, use ranks for the education and economic variables.
                # Hold starting position in the outcome fixed when assessing later position.
                v=z.groupby('year')[[pred+'0',target+'0',target+'1']].rank(pct=True)
                design=np.column_stack([pd.get_dummies(z.year,dtype=float),v[target+'0']])
                Q=np.linalg.qr(design)[0]
                x=v[pred+'0'].to_numpy();y=v[target+'1'].to_numpy()
                x-=Q@(Q.T@x);y-=Q@(Q.T@y)
                x/=np.linalg.norm(x);y/=np.linalg.norm(y)
                r=x@y;G=z.code.nunique();n=len(z)
                sc=pd.Series((x*y-r*(x*x+y*y)/2)/(1-r*r)).groupby(z.code.to_numpy()).sum()
                se=np.sqrt((sc@sc)*G/(G-1)*(n-1)/(n-design.shape[1]-1))
                zz=np.arctanh(r);w=student.ppf(.975,G-1)*se
                row.update(r=r,lo=np.tanh(zz-w),hi=np.tanh(zz+w),p=2*student.sf(abs(zz/se),G-1))
d=pd.DataFrame(tests)
order=d.p.dropna().sort_values()
d.loc[order.index,'holm']=np.minimum(1,np.maximum.accumulate(order.to_numpy()*(len(d)-np.arange(len(order)))))
d.to_csv('directions.csv',index=False)
pd.DataFrame(spells).to_csv('spells.csv',index=False)
pd.DataFrame(levels).to_csv('level_correlations.csv',index=False)
pd.concat(peers).to_csv('ranks.csv.gz',index=False)
events=pd.DataFrame(spells).sort_values(['metric','code','start'])
first=events.drop_duplicates(['metric','code']).copy()
first['initially_top']=first.start==1995
lasting=events[events.duration>=5].drop_duplicates(['metric','code'])
country=first.merge(lasting[['metric','code','start','end']].rename(columns={'start':'first_five_year_spell','end':'spell_last_observed'}),on=['metric','code'],how='left')
country.to_csv('countries.csv',index=False)
assert not first.loc[first.observed_crossing,'start'].eq(1995).any()
assert all((rankset['top'].sum()==int(len(rankset)//4)) for _,rankset in pd.concat(peers).groupby(['metric','year']))
