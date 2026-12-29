"""Observed paired differences before, during and after the next movement."""
from common import *
def collect():
    pairs=pd.read_csv(R/'pairs.csv')
    q=windows()
    prior_codes=['p_'+f for f in features]
    timings=['p_','now_','later_']
    ids=['stage','year','code']
    panel=q.set_index(ids)
    write(q[ids+['prior','outcome']+[p+f for p in timings for f in features]],'signals_by_system')
    leads=[]; summaries=[]
    for variant in ['main','region','tight','similar_prior','spaced','early','clean']:
        subset=pairs[pairs.kind.eq('main' if variant=='similar_prior' else variant)&pairs.discordant].copy()
        if variant=='similar_prior':subset=subset[subset.abs_prior_gap<=3].copy()
        l=subset.left_outcome.map(CATS.index)>subset.right_outcome.map(CATS.index)
        for key in ['','_outcome']:
            subset['first'+key]=np.where(l,subset['left'+key],subset['right'+key])
            subset['second'+key]=np.where(l,subset['right'+key],subset['left'+key])
        for (stage,pr),g in subset.groupby(['stage','prior']):
            for a,b in [('up','flat'),('up','down'),('flat','down'),('up','other')]:
                h=g[g.first_outcome.eq(a)&(g.second_outcome.eq(b) if b!='other' else True)]
                if not len(h):continue
                def get(side):
                    ix=pd.MultiIndex.from_frame(h[['stage','year',side]].rename(columns={side:'code'}))
                    return panel.loc[ix]
                A=get('first');B=get('second')
                meta=dict(variant=variant,stage=stage,prior=pr,first=a,second=b,pairs=len(h),systems=len(set(h['first'])|set(h['second'])))
                def diff(f):return A[f].to_numpy()-B[f].to_numpy()
                summaries.append(dict(**meta,previous_gap=diff('previous').mean(),ratio_gap=diff('ratio').mean(),change_gap=diff('change').mean(),roll_component=diff('pupils').mean(),population_component=diff('population').mean(),no_extra_pupils=sum(A.droll<=0),second_had_more=sum(B.droll>0)))
                for v in features:
                    x=A['p_'+v].to_numpy();y=B['p_'+v].to_numpy();d=x-y
                    valid=np.isfinite(d)
                    r=diff('later_'+v);now=diff('now_'+v)
                    def m(z):return np.mean(z) if len(z) else np.nan
                    def med(z):return np.median(z) if len(z) else np.nan
                    same=valid&np.isfinite(r);joint=valid&np.isfinite(now)
                    leads.append(dict(**meta,variable=v,n=valid.sum(),prior_first=m(x[valid]),prior_second=m(y[valid]),
                                      gap=m(d[valid]),median_gap=med(d[valid]),higher=(d>0).sum(),lower=(d<0).sum(),
                                      during_n=joint.sum(),earlier_same_during=m(d[joint]),during_gap=m(now[joint]),
                                      reverse_n=same.sum(),earlier_same_later=m(d[same]),later_gap=m(r[same])))
    write(pd.DataFrame(leads),'signal_gaps')
    write(pd.DataFrame(summaries),'decomposition')
if __name__=='__main__':collect()
