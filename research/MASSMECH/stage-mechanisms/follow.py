"""Matched historical school changes after a reported mandate extension. Exploratory."""
from design import *
def law_check():
    x=panel()
    g=x.groupby(['code','stage'])
    x['previous']=g.dE.shift(3)
    x['late']=g.nextE.shift(-3)
    x['nextlaw']=g.law.shift(-1)
    x['laterlaw']=g.law.shift(-2)
    x['postlaw']=g.duration.shift(-1)
    coords=['E','dE','I','dI','dA','duration']
    cases=[];stats=[];support=[]
    for s in S:
        q=x[x.stage.eq(s)&x.year.between(2002,2021)].dropna(subset=coords+['nextE','law']).copy()
        sc=q[coords].std().values
        gaps=[]
        for i,r in q[q.law==1].iterrows():
            # t is the last year before the reported change. Do not use subsequent enrolment to match.
            pool=q[(q.law==0)&q.region.eq(r.region)&q.year.eq(r.year)]
            dif=(pool[coords].to_numpy()-r[coords].to_numpy(float))/sc
            d=np.sqrt((dif**2).sum(axis=1))
            order=np.argsort(d,kind='stable')[:3]
            chosen=pool.iloc[order].copy()
            support.append(dict(stage=s,treated=r.code,year=r.year+1,region=r.region,candidates=len(pool),selected=len(chosen)))
            for _,c in chosen.iterrows():
                data=dict(stage=s,treated=r.code,year=int(r.year+1),control=c.code,region=r.region,
                          old=r.duration,new=r.postlaw,control_no_further=(c.nextlaw==0 and c.laterlaw==0))
                for k in coords+['previous','nextE','late','nextN','nextA']:
                    data['extension_'+k]=r[k];data['control_'+k]=c[k]
                cases.append(data)
    p=pd.DataFrame(cases)
    save(p,'law_pairs');save(pd.DataFrame(support),'law_support')
    for s,f in p.groupby('stage'):
        for label,sub in [('all',f),('no_later_control',f[f.control_no_further]),
                          ('common_pre',f.dropna(subset=['extension_previous','control_previous'])),
                          ('close',f[(abs(f.extension_E-f.control_E)<=10)&(abs(f.extension_dE-f.control_dE)<=5)&
                                     (abs(f.extension_duration-f.control_duration)<=2)])]:
            for v in coords+['previous','nextE','late','nextN','nextA']:
                u=['extension_'+v,'control_'+v]
                b=sub.dropna(subset=u)
                if not len(b):continue
                z=b.groupby(['treated','year'])[u].mean()
                country=z.groupby('treated').mean()
                diff=country[u[0]]-country[u[1]]
                stats.append(dict(stage=s,sample=label,variable=v,treated=len(country),events=len(z),controls=b.control.nunique(),
                                changed=country[u[0]].mean(),other=country[u[1]].mean(),gap=diff.mean(),positive=(diff>0).sum(),median=diff.median()))
    save(pd.DataFrame(stats),'law_followup')
def extra():
    p=read('pay_windows')
    rows=[]
    for s,g in p.groupby('stage'):
        for c,mask in [('compression',g.paycut),('stable',abs(g.dW)<5),('sustained',g.sustained),('persistent_low',g.persistent_low)]:
            z=g[mask].dropna(subset=['nextG','nextB']).sort_values('year').drop_duplicates('code')
            pu=z.nextG.gt(0);hh=z.nextB.gt(0)
            rows.append(dict(stage=s,group=c,systems=len(z),both=(pu&hh).sum(),public_only=(pu&~hh).sum(),
                             household_only=(~pu&hh).sum(),neither=(~hh&~pu).sum()))
    save(pd.DataFrame(rows),'spending_together')
    # Country-level pairs for compression and stable episodes may come from different years.
    v=read('within_system')
    save(v.groupby(['stage','outcome']).agg(systems=('code','size'),compression=('compression','mean'),
         stable=('stable','mean'),gap=('difference','mean')).reset_index(),'paired_pay')
if __name__=='__main__':law_check();extra()
