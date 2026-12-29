"""Independent checks on aggregate files. Optional argument is prior *aggregate* DHS CSV."""
from pathlib import Path
import sys
from itertools import product
import numpy as np
import pandas as pd
from scipy.stats import t, norm
from math import comb, isclose

root=Path(__file__).resolve().parent
def get(f): return pd.read_csv(root/(f+'.csv'),dtype={'survey':str})
def close(x,y,tol=3e-6): np.testing.assert_allclose(x,y,atol=tol,rtol=0,equal_nan=True)

inv,d,ais,omit,summary,ends=map(get,['inventory','surveys','ais','omissions','summary','endpoints'])
both=pd.concat([d,ais],ignore_index=True)
k=['iso3','survey','age','metric']
pairs=[('primary','secondary'),('secondary','higher')]
ages=['25-34','30-39']
metrics=['primary','secondary','higher','secondary_given_primary','higher_given_secondary']
allkeys={(r.iso3,r.survey,a,m) for r in inv.itertuples() if r.scope in ['DHS','AIS'] and r.reported>0 for a,m in product(ages,metrics)}
listed=pd.concat([both[k],omit[k]])
assert set(map(tuple,listed.values))==allkeys and not listed.duplicated().any()
assert set(ais.survey)=={'2005ais'} and '2005ais' not in d.survey.values
assert not d[(d.iso3=='PHL')&(d.year==1998)].metric.isin(['secondary','secondary_given_primary','higher_given_secondary']).any()
for r in inv.itertuples():
    assert len(both[(both.survey==r.survey)&(both.iso3==r.iso3)])==r.reported
for s in ['top','bottom','all']:
    assert both[s].between(0,100).all()
for s in ['top','bottom']:
    assert (both['n_'+s]>=100).all() and (both['psus_'+s]>=20).all()
    assert (both['n_'+s]%10==0).all() and (both['miss_'+s]<=15).all()
assert (both.miss_joint<=15).all()
assert ((both.n_top+both.n_bottom)<=both.n_all+10).all()
close(both.gap,both.top-both.bottom)
half=t.ppf(0.975,both.df)*both.se
close(both.hi,both.gap+half)
close(both.lo,both.gap-half)
assert (both.se+1e-6>=(both.se_top-both.se_bottom).abs()).all() and (both.se<=both.se_top+both.se_bottom+1e-6).all()
ratios=0
for vals in ['all','top','bottom','n_top','n_bottom','n_all']:
    tab=both.pivot(index=k[:3],columns='metric',values=vals)
    for a,b in pairs:
        c=b+'_given_'+a
        part=tab[[a,b,c]].dropna()
        if vals.startswith('n_'):
            close(part[a],part[b]); assert part[c].le(part[a]).all()
        else:
            assert part[a].ge(part[b]).all()
            close(100*part[b]/part[a],part[c],tol=.00005)
            ratios+=len(part)
print('Verified',len(d),'DHS and',len(ais),'AIS gaps,',len(omit),'omissions,',ratios,'conditional ratios.')
if len(sys.argv)>1:
    old=pd.read_csv(sys.argv[1])
    old=old[old.group.eq('top40 minus bottom40')].copy()
    old['metric']=old.measure.map({'primary_or_more':'primary','secondary_or_more':'secondary','higher':'higher','higher_if_secondary_or_more':'higher_given_secondary'})
    old=old.dropna(subset=['metric'])
    ph=d.query("iso3=='PHL' and metric!='secondary_given_primary'").merge(old[['year','age','metric','pct_or_gap','se']],on=['year','age','metric'],validate='one_to_one')
    close(ph.gap,ph.pct_or_gap);close(ph.se_x,ph.se_y)
    print('Verified against earlier PH aggregate',len(ph),'shared gap estimates and standard errors.')

def exact(a,b,c,d):
    m,n=a+b,c+d; k=a+c
    if not min(m,n,k,b+d):return np.nan
    ways=[comb(m,i)*comb(n,k-i) for i in range(max(0,k-n),min(m,k)+1)]
    observed=comb(m,a)*comb(n,c)
    return sum(w for w in ways if w<=observed)/sum(ways)
for age in ages:
    probs=[]
    for a,b in pairs:
        tag=a+'_'+b
        sub=d[(d.iso3!='PHL')&(d.age==age)&d.gap.notna()&d.se.notna()]
        obs=sub.pivot(index=['iso3','year','survey'],columns='metric',values=['gap','se','bottom']).sort_index()
        obs=obs.dropna(subset=[(f,m) for f in ['gap','se'] for m in (a,b)]).reset_index()
        obs=obs.drop_duplicates(subset=[('iso3',''),('year','')])
        check=ends[(ends.analysis=='endpoints')&(ends.age==age)&(ends.pair==tag)&(ends.iso3!='PHL')].set_index('iso3')
        cells=[0]*4; resolved=0; gains=0
        for code,ss in obs.groupby([('iso3','')]):
            if len(ss)<2: continue
            if isinstance(code, tuple):code=code[0]
            s,e=ss.iloc[0],ss.iloc[-1]
            row=check.loc[code]
            diffs=[]; clear=[]
            for stage,p in [(a,'lower'),(b,'upper')]:
                assert (row[p+'_first'],row[p+'_last'])==(s['year',''],e['year',''])
                delta=e['gap',stage]-s['gap',stage]
                se=np.hypot(s['se',stage],e['se',stage]); marg=norm.ppf(.9875)*se
                close([delta,se,delta-marg,delta+marg],row[[p+'_'+x for x in ('change','se','lo_joint','hi_joint')]].astype(float))
                diffs.append(delta);clear.append(abs(delta)>marg)
            cells[2*int(diffs[0]>=0)+int(diffs[1]<=0)]+=1
            resolved+=int(all(clear))
            gains+=int(e['bottom',a]>s['bottom',a])
        line=summary[(summary.age==age)&(summary.pair==tag)&(summary.analysis=='endpoints')].iloc[0]
        assert len(check)==sum(cells)==line.countries==line.windows
        assert cells==list(line[['both','narrow_only','widen_only','neither']])
        assert resolved+line.joint_unresolved==len(check) and gains==line.bottom_gained
        pval=exact(*cells)
        if age=='25-34':
            close(line.fisher_p,pval);probs.append((pval,line.holm_p))
        print('Checked',age,tag,cells,'Fisher',pval,'resolved',resolved)
    prior=0
    for i,(p,adj) in enumerate(sorted(probs,key=lambda x: x[0] if np.isfinite(x[0]) else 1.1)):
        if np.isnan(p): assert np.isnan(adj)
        else:
            prior=max(prior,min(1,(2-i)*p));close(adj,prior)
# Verify the supplement's direction counts, independently using every available
# published cell. WIDE percentage points are printed to eight decimals.
wide=get('wide/cells'); labels=get('wide/summary'); details=get('wide/endpoints')
assert not wide.duplicated(['iso3','year','metric']).any()
assert not wide[wide.minimum_count.notna()][['q1','q2','q4','q5']].isna().any().any()
close((wide.q1+wide.q2)/2,wide.bottom)
close((wide.q4+wide.q5)/2,wide.top)
close(wide.top-wide.bottom,wide.gap)
valid=wide[(wide.iso3!='PHL')&(wide.minimum_count>=50)]
coord=valid.pivot(index=['iso3','year'],columns='metric',values='gap')
wtests=[]
for a,b in pairs+[('primary','lower'),('secondary','four'),('secondary','attendance'),('lower','secondary')]:
    tag=a+'_'+b
    z=coord[[a,b]].dropna().sort_index()
    groups=z.groupby(level=0)
    delta=(groups.last()-groups.first()).round(6)
    delta=delta.loc[groups.size()>1]
    lower,upper=delta[a]<0,delta[b]>0
    result=[int(x.sum()) for x in [lower&upper,lower&~upper,~lower&upper,~lower&~upper]]
    sub=labels[labels.pair.eq(tag)&labels.check.isin(['primary_analysis','alternate_measure','posthoc_lower_upper'])].iloc[0]
    assert result==list(sub[['both','narrow_only','widen_only','neither']])
    country=details[(details.pair==tag)&(details.selection=='n50')&(details.status=='included')].set_index('iso3')
    assert set(country.index)==set(delta.index)
    close(country.loc[delta.index,['x_gap_change','y_gap_change']].values,delta.values)
    if (a,b) in pairs:
        p=exact(*result);close(p,sub.fisher_two_sided)
        wtests.append((p,sub.holm_two))
    print('Verified WIDE',tag,result)
(p1,a1),(p2,a2)=sorted(wtests)
close([min(2*p1,1),min(1,max(p2,2*p1))],[a1,a2])
if (root/'nesting_by_country.csv').exists():
    nest=get('nesting_by_country').query("check=='all_three'").set_index('iso3')
    common=coord[['primary','secondary','higher']].dropna().sort_index().groupby(level=0)
    delta=(common.last()-common.first()).loc[common.size()>1]
    assert set(nest.index)==set(delta.index)
    close(delta.to_numpy(),nest.loc[delta.index,['primary_change','middle_change','higher_change']].to_numpy())
    assert (delta.lt(0).astype(int).diff(axis=1).gt(0).any(axis=1)==nest.loc[delta.index,'violation']).all()
    print('Verified WIDE joint dates and directions for',len(nest),'countries.')
print('All checks passed.')
