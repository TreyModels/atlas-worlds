from econ import *
from scipy.stats import t as student, false_discovery_control
from pathlib import Path
out=Path('matched')
out.mkdir(exist_ok=True)
levels=['upper_completion','lower_completion','primary_completion','tertiary_gross','upper_gross','lower_gross','primary_gross']
samples=['all','LMIC','low','middle','lower_middle','upper_middle','high']
def subsets(d):
    return {'all':d,'LMIC':d[d.lmic],'low':d[d.low],'middle':d[d.lmic&~d.low],
            'lower_middle':d[d['class'].eq('Lower middle income countries')],
            'upper_middle':d[d['class'].eq('Upper middle income countries')],
            'high':d[d['class'].eq('High income countries')]}
outcomes=['employment_growth','wage_growth','nonfarm_growth','farm_growth','wage_share','farm_share','urban_share','employment_rate','wage_rate','farm_rate','working_age_log','productivity','unemployment']
def prepare(st,h):
    a,at=windows(h)
    a['arm']=group(at,'gdp_pc',st,'base')
    a['income']=at('gdp_pc',0)
    a['school']=at(st,0)
    a['school_change']=at(st,1)-at(st,0)
    a['income_change']=at('gdp_pc',1)-at('gdp_pc',0)
    a['education_pre']=at(st,0)-at(st,-1)
    a['income_pre']=at('gdp_pc',0)-at('gdp_pc',-1)
    a['farm0']=at('farm_share',0)
    a['wage0']=at('wage_share',0)
    for y in outcomes+['gdp_pc',st]:
        for j,label in [(-2,'lead'),(-1,'prior'),(0,'during'),(1,'after')]:
            a[y+'_'+label]=at(y,j+1)-at(y,j)
    a=a[support(at,st)].dropna(subset=['arm','income','school','education_pre','income_pre']+[y+'_'+t for y in outcomes[:8]+[st] for t in ['prior','during','after']])
    a['arm']=a.arm.astype(int)
    return a
def match(d,arms,cal=(40,10),adjust='levels',reuse=True,region=False):
    # Equal weight per anchor country. A single closest eligible neighbour per other arm.
    rr=[]
    for year,f in d.groupby('year'):
        a=f[f.arm==arms[0]].copy()
        if a.empty:continue
        sets=[]
        for arm in arms[1:]:
            b=f[f.arm==arm]
            if b.empty:break
            d0=np.abs(a.income.to_numpy()[:,None]-b.income.to_numpy())
            d1=np.abs(a.school.to_numpy()[:,None]-b.school.to_numpy())
            dist=(d0/cal[0])**2+(d1/cal[1])**2
            valid=(d0<=cal[0])&(d1<=cal[1])
            if region:valid&=a.region.to_numpy()[:,None]==b.region.to_numpy()
            if adjust=='trend':
                for k,limit in [('education_pre',4),('income_pre',10)]:
                    diff=np.abs(a[k].to_numpy()[:,None]-b[k].to_numpy())
                    dist+=(diff/limit)**2
                    valid&=diff<=limit
            if adjust=='labour':
                for k,limit in [('farm0',15),('wage0',15)]:
                    diff=np.abs(a[k].to_numpy()[:,None]-b[k].to_numpy())
                    valid&=diff<=limit
                    dist+=(diff/limit)**2
            dist[~valid]=np.inf
            sets.append((b,dist))
        if len(sets)!=len(arms)-1:continue
        if reuse:
            ok=np.all([np.isfinite(dist).any(1) for b,dist in sets],axis=0)
            if not ok.any():continue
            anchors=a.iloc[np.where(ok)[0]].copy()
            ids=anchors.code+'_'+str(year)
            anchors['set']=ids
            rr.append(anchors)
            for b,dist in sets:
                t=b.iloc[dist[ok].argmin(1)].copy()
                t['set']=ids.to_numpy()
                rr.append(t)
        else:
            # Sequentially take the closest feasible set and remove all its members.
            while len(a):
                best=sum(v.min(1) for b,v in sets)
                i=best.argmin()
                if not np.isfinite(best[i]):break
                ident=a.code.iloc[i]+'_'+str(year)
                rr.append(a.iloc[[i]].assign(set=ident))
                a=a.drop(a.index[i])
                for b,dist in sets:
                    j=dist[i].argmin()
                    rr.append(b.iloc[[j]].assign(set=ident))
                    dist[:,j]=np.inf
                    dist[i,:]=np.inf
                sets=[(b,np.delete(dist,i,axis=0)) for b,dist in sets]
    if not rr:return pd.DataFrame()
    z=pd.concat(rr,ignore_index=True)
    anchor=z[z.arm==arms[0]]
    weights=1/anchor.groupby('code').code.transform('size')/anchor.code.nunique()
    z['wt']=z['set'].map(dict(zip(anchor['set'],weights)))
    assert np.allclose(z.groupby('arm').wt.sum(),1)
    return z
def analyze(z,arms,meta,ys,save=False):
    if z.empty:return []
    tags={ (3,2):'school_when_growing',(3,1):'growth_with_school',(3,0):'both_vs_neither',(1,0):'school_when_flat',(2,0):'growth_without_school'}
    vec={tags[arms]:np.array([1,-1])} if len(arms)==2 else {name:coef[list(arms)] for name,coef in contrasts.items()}
    rows=[]
    for y in ys:
        cols=[y+'_'+k for k in ['prior','during','after','lead']]
        valid=z[cols[:3]].notna().all(axis=1)
        q=z[z['set'].isin(z.groupby('set').apply(lambda df:valid.loc[df.index].all(),include_groups=False).loc[lambda x:x].index)].copy() if not valid.all() else z
        if q.empty:continue
        if not valid.all():
            q=q.copy()
            anchor=q[q.arm==arms[0]]
            q['wt']=q['set'].map(dict(zip(anchor['set'],1/anchor.groupby('code').code.transform('size')/anchor.code.nunique())))
        counts=q.groupby('arm').code.nunique()
        anchor=q[q.arm==arms[0]]
        common=dict(meta,outcome=y,unit=unit(y),sets=len(anchor),min_country=int(counts.min()),countries=q.code.nunique())
        for arm in arms:
            t=q[q.arm==arm]
            common[names[arm]+'_countries']=counts[arm]
            for k in ['income','school','income_pre','education_pre','farm0','wage0']:
                common[names[arm]+'_'+k]=t[k]@t.wt
        for tag,coef in vec.items():
            if len(arms)==4 and tag not in ['interaction','school_when_growing','school_when_flat','both_vs_neither','growth_with_school','growth_without_school']:continue
            r=dict(common,contrast=tag)
            mask=dict(zip(arms,coef))
            for k in ['income','school','income_pre','education_pre','wage0','farm0']:
                r[k+'_gap']=sum(mask[i]*r[names[i]+'_'+k] for i in arms)
            for period in ['prior','during','after','change','post_change','earlier']:
                if period=='change':value=q[cols[2]]-q[cols[0]]
                elif period=='post_change':value=q[cols[2]]-q[cols[1]]
                elif period=='earlier':value=q[cols[0]]-q[cols[3]]
                else:value=q[y+'_'+period]
                if value.isna().any():continue
                avg=(value*q.wt).groupby(q.arm).sum()
                est=sum(avg.loc[i]*mask[i] for i in arms)
                r[period]=est
                for i in arms:r[names[i]+'_'+period]=avg.loc[i]
                # Cluster all uses of the same country in either arm.
                scr=(q.wt*q.arm.map(mask)*(value-q.arm.map(avg))).groupby(q.code).sum()
                n=len(scr)
                se=np.sqrt(np.dot(scr,scr)*n/(n-1)) if n>1 else np.nan
                if counts.min()>=8 and se>1e-12:
                    crit=student.ppf(.975,counts.min()-1)
                    r[period+'_lo']=est-crit*se
                    r[period+'_hi']=est+crit*se
                    r[period+'_p']=2*student.sf(abs(est/se),counts.min()-1)
            rows.append(r)
    return rows
def run():
    allrows=[]
    matches=[]
    coverage=[]
    for st in levels:
        for h in [3,5]:
            raw=prepare(st,h)
            for scope,d in subsets(raw).items():
                for arms in [(3,2,1,0),(3,2),(3,1),(3,0),(1,0),(2,0)]:
                    opts=[('main',(40,10),'levels',True,False)]
                    if scope in ['all','LMIC','middle'] and st in ['upper_completion','upper_gross','tertiary_gross'] and h==3:
                        opts += [('tight',(25,5),'levels',True,False),('wide',(60,15),'levels',True,False),('no_reuse',(40,10),'levels',False,False),('prior_trends',(40,10),'trend',True,False),('same_region',(40,10),'levels',True,True),('labour_baseline',(40,10),'labour',True,False)]
                    for variant,cal,adjust,reuse,region in opts:
                        z=match(d,arms,cal,adjust,reuse,region)
                        meta=dict(stage=st,horizon=h,sample=scope,design='four' if len(arms)==4 else 'pair',variant=variant,arms=''.join(map(str,arms)))
                        coverage.append(dict(meta,eligible_anchors=d[d.arm==arms[0]].code.nunique(),matched_anchors=0 if z.empty else z[z.arm==arms[0]].code.nunique(),sets=0 if z.empty else z['set'].nunique(),fewest_countries=0 if z.empty else z.groupby('arm').code.nunique().min()))
                        if z.empty:continue
                        if variant=='main':
                            matches.append(z[['code','year','arm','income','school','education_pre','income_pre','region','set','wt']].assign(**meta))
                        ys=outcomes+[st,'gdp_pc'] if variant=='main' else outcomes[:8]+[st]
                        allrows.extend(analyze(z,arms,meta,ys))
                print(st,h,scope,flush=True)
    f=pd.DataFrame(allrows)
    pval=f.change_p.fillna(1).to_numpy()
    idx=np.argsort(pval)
    f['holm']=np.minimum(1,np.maximum.accumulate(pval[idx]*np.arange(len(idx),0,-1)))[np.argsort(idx)]
    f['by']=false_discovery_control(pval,method='by')
    f.to_csv(out/'contrasts.csv.gz',index=False)
    pd.DataFrame(coverage).to_csv(out/'coverage.csv',index=False)
    pd.concat(matches).to_csv(out/'matches.csv.gz',index=False)
    print('results',len(f),f.change_p.count(),sum(f.holm<.05))
if __name__=='__main__':run()
