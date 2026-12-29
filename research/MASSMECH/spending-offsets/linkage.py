"""Display all originally matched cases. Supplemental bounds and annual-path checks."""
from pathlib import Path
import numpy as np
import pandas as pd
from offsets import ROOT,save
A = ROOT/'accounts'
ids=['id','code','stage','start','end']
main=pd.read_csv(ROOT/'original.csv')[ids+['pay_path','government','household','share_needed']]
for stem in ['oecd','national','uis']:
    x=pd.read_csv(A/f'{stem}_events.csv')
    x=x[x.prior_pair & x.period.eq('after')].copy()
    keep=['status','dg','dh','subgrowth','offset']
    if stem!='uis':
        # Incomplete household records need not prevent observing public changes.
        x['dg']=x.g1-x.g0
        x['dh']=x.h1-x.h0
        x['max_if_h0_missing']=(x.h1/(-x.dg)).where(x.h0.isna()&x.dg.lt(0)&(~x.break_h))
        keep+=['total_only_growth','max_if_h0_missing']
    main=main.merge(x[ids+keep].rename(columns={k:stem+'_'+k for k in keep}),
                    how='inner',on=ids,validate='1:1')
assert len(main)==14
save(main,'linked_cases')

raw=pd.read_csv(A/'oecd_input.csv')
raw=raw[raw.flag_z.eq('A') & raw.z.gt(0)&raw.population.gt(0)].set_index(['code','stage','year'])
def annual(row,per):
    y=[(row.code,row.stage,k) for k in range(row.start,row.end+1)]
    if not all(k in raw.index for k in y): return 'missing'
    val=np.array([raw.loc[k,'z']/(raw.loc[k,'population'] if per else 1.) for k in y])
    return 'up_each_year' if np.all(np.diff(val)>0) else 'up_net_only' if val[-1]>val[0] else 'not_up_net'
parts=[]
for stem in ['oecd','national']:
    for unit in ['same_dates','panel']:
        x=pd.read_csv(A/f'{stem}_{unit}.csv')
        if unit=='same_dates': x=x[x.prior_pair].copy()
        x=x[x.pair & x.totalgrowth.notna()].copy()
        y=x[x.groupby(['code','start']).stage.transform('size').eq(3)].copy()
        assert not y.duplicated(['code','stage','start']).any()
        y['sample']=unit
        y['measure']=stem
        y['path']=[annual(r,stem=='oecd') for r in y.itertuples()]
        assert ((y.path=='missing')|y.path.str.startswith('up_').eq(y.totalgrowth>0)).all()
        parts.append(y[['measure','sample','code','stage','start','end','dg','dh','dsub','subgrowth',
                        'status','offset','dtotal','totalgrowth','path']])
p=pd.concat(parts,ignore_index=True)
save(p,'balanced_accounts')
counts=[]
for (measure,sample,stage),w in p.groupby(['measure','sample','stage']):
    for label,d in [('all',w),('cut',w[w.dg<0]),('noncut',w[w.dg>=0])]:
        counts.append(dict(measure=measure,sample=sample,stage=stage,condition=label,
            countries=d.code.nunique(),windows=len(d),hh_up=sum(d.dh>0),full=sum(d.status=='full'),
            partial=sum(d.status=='partial'),none=sum(d.status=='none'),both_payers_net_up=sum(d.dsub>0),
            all_sources_net_up=sum(d.dtotal>0),annual_coverage=sum(d.path!='missing'),
            all_sources_up_each_year=sum(d.path=='up_each_year'),median_offset=d.offset.dropna().median() if d.offset.notna().any() else np.nan))
save(pd.DataFrame(counts),'balanced_summary')

# Larger cuts and country concentration on that same set of dates. Post hoc.
checks=[]
for measure in ['oecd','national']:
    source=pd.read_csv(A/f'{measure}_panel.csv')
    k=['code','stage','start','end']
    f=p[(p.measure==measure)&(p['sample']=='panel')].merge(
        source[k+['ggrowth','hgrowth','sum_round_sensitive','g_round_sensitive']],on=k,validate='1:1')
    assert len(f)==3*73
    for stage,a in f.groupby('stage'):
        c=a[a.dg<0]
        for cut,s in [('all',c),('at_least_5pct',c[c.ggrowth<=-5]),
                      ('clear_signs',c[~c.sum_round_sensitive.eq(True)&~c.g_round_sensitive.eq(True)])]:
            full=s[s.status=='full']
            checks.append(dict(measure=measure,stage=stage,cut=cut,
                windows=len(s),countries=s.code.nunique(),household_up=(s.dh>0).sum(),
                full=len(full),full_countries=full.code.nunique(),total_up=(s.dtotal>0).sum(),
                codes=' '.join(f'{a}:{n}' for a,n in sorted(full.code.value_counts().items()))))
save(pd.DataFrame(checks),'balanced_size')
