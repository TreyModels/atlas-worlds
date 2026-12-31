"""Check employment, occupational and wage-work changes on common birth-cohort dates."""
from transition import *
def collect():
    d=pd.read_csv(raw/'EMP_3EMP_SEX_AGE_STE_NB_A.csv.gz',low_memory=False)
    d=d[d.ref_area.ne('USA')&d.sex.eq('SEX_T')&d.obs_status.isna()&d.classif1.isin(['AGE_YTHBANDS_Y20-24','AGE_YTHBANDS_Y25-29'])&d.classif2.isin(['STE_AGGREGATE_EES','STE_AGGREGATE_TOTAL'])]
    d=d.rename(columns={'ref_area':'code','time':'year'})
    d['field']=d.classif2.str.split('_').str[-1]+'_'+d.classif1.str[-5:-3]
    p=d.pivot(index=keys,columns='field',values='obs_value')
    p.to_csv(root/'wage.csv.gz',compression={'method':'gzip','mtime':0})
def run():
    if '--rebuild' in sys.argv:collect()
    occ=pd.read_csv(root/'age_occupation.csv.gz').set_index(keys)
    wage=pd.read_csv(root/'wage.csv.gz').set_index(keys)
    a=source().set_index(keys)
    a=a.join(occ,how='inner').join(wage.rename(columns={'TOTAL_20':'TOTAL_20_w','TOTAL_25':'TOTAL_25_w'}),how='inner')
    for k in ['20','25']:
        a=a[a['TOTAL_'+k].gt(0)&a['L34_'+k].between(0,a['TOTAL_'+k])&a['EES_'+k].between(0,a['TOTAL_'+k+'_w'])]
        a=a[a['X_'+k].fillna(0).le(.05*a['TOTAL_'+k])]
        a=a[(a['TOTAL_'+k]/a['TOTAL_'+k+'_w']-1).abs()<.02]
        a['grad_'+k]=a['grad'+k]
        a['skill_'+k]=100*a['L34_'+k]/a['TOTAL_'+k]
        a['paid_'+k]=100*a['EES_'+k]/a['TOTAL_'+k+'_w']
        a['skill_pop_'+k]=a['skill_'+k]*a['e_t_'+k]/100
        a['paid_pop_'+k]=a['paid_'+k]*a['e_t_'+k]/100
    a=a.reset_index()
    d=windows(a,5)
    metrics=['u_t','e_t','p_t','skill','paid','skill_pop','paid_pop','grad']
    for k in metrics:
        d[k+'_change']=d['m_'+k+'_25']-d[k+'_20']
        d[k+'_initial']=d[k+'_20']-d[k+'_25']
        d[k+'_period']=d['m_'+k+'_25']-d[k+'_25']
    fields=[k+'_change' for k in metrics]
    z=d.dropna(subset=fields)
    z=z.groupby(['code','year'],as_index=False).first()
    # Midpoint accounting for each cohort, then country means.
    parts=[]
    for field in ['skill','paid']:
        delta=z.e_t_change*(z[field+'_20']+z['m_'+field+'_25'])/200
        mix=z[field+'_change']*(z.e_t_20+z.m_e_t_25)/200
        assert np.allclose(delta+mix,z[field+'_pop_change'])
        for label,v in [('all',z),('pre2020',z[z.year<=2014]),('LMIC',z[z.income_group.ne('High income countries')]),('peers',z[z.code.isin(peers)])]:
            part=pd.DataFrame({'code':v.code,'employment':delta.loc[v.index],'job_mix':mix.loc[v.index]}).groupby('code').mean()
            parts.append(dict(group=label,outcome=field,countries=len(part),employment=part.employment.mean(),
                              job_mix=part.job_mix.mean(),total=part.sum(axis=1).mean()))
    pd.DataFrame(parts).to_csv(root/'accounting.csv',index=False,float_format='%.8g')
    out=[]
    for scope,p in [('all',z),('pre2020',z[z.year<=2014]),('LMIC',z[z.income_group.ne('High income countries')]),
                    ('peers',z[z.code.isin(peers)]),('nonoverlap',z[z.year.mod(5).eq(0)])]:
        g=p.groupby('code')
        for k in metrics:
            a=g[k+'_change'].mean()
            if len(a)<5:continue
            ci=t.ppf(.975,len(a)-1)*a.std()/np.sqrt(len(a))
            out.append(dict(scope=scope,metric=k,countries=len(a),windows=len(p),early=g[k+'_20'].mean().mean(),late=g['m_'+k+'_25'].mean().mean(),
                change=a.mean(),low=a.mean()-ci,high=a.mean()+ci,positive=int(a.gt(0).sum()),same_year_gap=g[k+'_initial'].mean().mean(),older_change=g[k+'_period'].mean().mean()))
    r=pd.DataFrame(out)
    r.to_csv(root/'paths.csv',index=False,float_format='%.8g')
    print(r.query("scope=='all'").round(2).to_string(index=False))
    rows=[]
    for exposure in ['degree_rate','tertiary_gross','upper_completion','grad20']:
        for target in ['u_t','e_t','skill','paid','skill_pop','paid_pop']:
            q=z.copy()
            q['predictor']=(q['m_'+exposure]-q[exposure])/10
            q['response']=q[target+'_change']
            q['gdp_change']=q.m_gdp_log-q.gdp_log
            q['adult_change']=q.m_e_older-q.e_older
            controls=[exposure,target+'_20','gdp_log','gdp_change','e_older','adult_change']
            for spec in ['basic','period_control']:
                terms=controls+([target+'_period'] if spec=='period_control' else [])
                v=q.dropna(subset=terms+['predictor','response','region'])
                v=v[v.groupby('code').code.transform('size')>=2]
                if v.empty:continue
                b=fit(v,terms)
                if b:rows.append(dict(signal=exposure,target=target,spec=spec,**b))
    results=adjust(pd.DataFrame(rows))
    results.to_csv(root/'path_drivers.csv',index=False,float_format='%.8g')
    print(results.query("holm<.05").round(3).to_string(index=False))
if __name__=='__main__':run()
