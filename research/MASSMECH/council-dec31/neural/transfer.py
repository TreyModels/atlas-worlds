"""Hold out both geography and time, then remove input groups one at a time."""
from regular import *
def groups(name):
    v=name.removeprefix('delta_')
    if v=='year':return 'calendar'
    if v.startswith(('finance_','aid','public_budget','domestic_budget','foreign_','education_share','tax_share')) or 'budget' in v:return 'finance'
    if v.startswith(('lag','fertility','population','working_age','urban_population','rural_population')) or v.endswith('_age') or 'birth_' in v or v in ['y_youth','y_adult_count','primary_age_share']:return 'demography'
    if v.startswith(('age_','age20','age25','study','observed_','survey_','y_','jobs_','public_','wage','self_','family_','own_','employees','employ','labour_','adult_','youth_','high_skill','low_skill','middle_skill','net_jobs','farm','nonfarm','service','industry','manufacturing','admin','education_jobs')) or any(t in v for t in ['_paid','_skill','_prime','_pay','_hourly','_employment','_premium','_adult_share','_jobs']):return 'work'
    if v.startswith(('primary','lower','upper','tertiary','secondary','first_')) or v in ['duration']:return 'schools'
    return 'economy'
def main():
    p,a,y,past=prepare(3)
    cats=pd.Series({name:groups(name) for name in a.columns})
    cats.rename('family').to_csv(root/'features.csv',index_label='feature')
    print(cats.value_counts(),flush=True)
    countries=sorted(p.code.unique())
    f=p.code.map({c:i%5 for i,c in enumerate(np.random.default_rng(2026).permutation(countries))})
    rows=[]
    for k in range(5):
        outer=f.ne(k)&p.year.le(2013)&y.notna().any(axis=1)
        val=outer&f.eq((k+1)%5)
        train=outer&~val
        test=f.eq(k)&p.year.between(2017,2021)
        assert not set(p.code[train])&set(p.code[test])
        assert p.year[train].max()+3<p.year[test].min()
        labels=y.to_numpy(float)
        keep=np.isfinite(labels[train]).sum(axis=0)>=40
        names=np.array(targets)[keep]
        j=labels[:,keep]
        mean=np.nanmean(j[train],axis=0)
        sd=np.nanstd(j[train],axis=0)
        sd=np.where(sd>1e-6,sd,1)
        norm=np.clip((j-mean)/sd,-5,5)
        values={}
        for block in ['all','schools','finance','work','demography','economy']:
            select=a if block=='all' else a.loc[:,cats.ne(block)]
            x,info=standardize(select,train)
            w,epochs=smaller(x[train],norm[train],(x[val],norm[val]),81+k)
            values[block]=predict(x[test],w)*sd+mean
            if block=='all':values['ridge']=ridge(x[train],norm[train],x[test])*sd+mean
        for idx,name in enumerate(names):
            q=p.loc[test,['code','year','income_group']].copy()
            q['outcome']=name
            q['actual']=y.loc[test,name]
            q['flat']=0
            q['drift']=past.loc[test,name].fillna(0)
            q['network']=values['all'][:,idx]
            q['ridge']=values['ridge'][:,idx]
            q['n_train']=np.isfinite(j[train,idx]).sum()
            for b in ['schools','finance','work','demography','economy']:
                q['without_'+b]=values[b][:,idx]
            rows.append(q.dropna(subset=['actual']))
        print('fold',k,flush=True)
    out=pd.concat(rows,ignore_index=True)
    out['h']=3
    out['split']='both'
    out.to_csv(root/'transfer_predictions.csv.gz',index=False,float_format='%.8g',compression={'method':'gzip','mtime':0})
    d=evaluate(out)
    d.to_csv(root/'transfer.csv',index=False,float_format='%.8g')
    print(d.query("scope=='all'")[['vs_flat','vs_ridge','vs_drift']].lt(0).sum(),flush=True)
    from scipy.stats import false_discovery_control
    results=[]
    for name,q in out.groupby('outcome'):
        if q.code.nunique()<5:continue
        errors=q[['network']+[c for c in out if c.startswith('without_')]].sub(q.actual,axis=0).abs().groupby(q.code).mean()
        for b in errors.columns[1:]:
            diff=errors[b]-errors.network
            se=diff.std()/np.sqrt(len(diff))
            v=diff.mean()
            m=t.ppf(.975,len(diff)-1)*se
            results.append(dict(outcome=name,removed=b[8:],countries=len(diff),full=errors.network.mean(),reduced=errors[b].mean(),
                       increase=v,low=v-m,high=v+m,p=2*t.sf(abs(v/se),len(diff)-1) if se else np.nan))
    result=pd.DataFrame(results)
    valid=result.p.notna()
    result.loc[valid,'q']=false_discovery_control(result.loc[valid,'p'])
    result.to_csv(root/'ablation.csv',index=False,float_format='%.8g')
    print(result.query('q<.05 and increase>0')[['outcome','removed','increase','q']].round(3).to_string(index=False))
if __name__=='__main__':main()
