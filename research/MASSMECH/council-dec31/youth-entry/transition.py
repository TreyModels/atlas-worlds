"""Compare age-specific occupations and participation by student status."""
from exposure import *
raw=Path.home()/'overnight-research-local'/'massmech-ilo'
def skills():
    z=pd.read_csv(raw/'EMP_3EMP_SEX_AGE_OCU_NB_A.csv.gz',low_memory=False)
    z=z[z.sex.eq('SEX_T')&z.ref_area.ne('USA')&z.obs_status.isna()&z.classif1.isin(['AGE_YTHBANDS_Y20-24','AGE_YTHBANDS_Y25-29'])&z.classif2.isin(['OCU_SKILL_TOTAL','OCU_SKILL_L34','OCU_SKILL_L1','OCU_SKILL_X'])]
    z=z.rename(columns={'ref_area':'code','time':'year'})
    z['band']=z.classif1.str[-5:].str[:2]
    z['field']=z.classif2.str.split('_').str[-1]+'_'+z.band
    p=z.pivot(index=keys,columns='field',values='obs_value')
    p.to_csv(root/'age_occupation.csv.gz',compression={'method':'gzip','mtime':0})
def age_jobs():
    d=pd.read_csv(root/'age_occupation.csv.gz').set_index(keys)
    a=inputs().set_index(keys)
    d=d.join(a[['e_t_20','e_t_25','u_t_20','u_t_25','population_20_24','population_25_29']])
    for suffix in ['20','25']:
        total=d['TOTAL_'+suffix]
        high=d['L34_'+suffix]
        d=d[high.between(0,total)&total.gt(0)&d['X_'+suffix].fillna(0).le(.05*total)]
        d['high_'+suffix]=100*high/total
        d['highpop_'+suffix]=d['high_'+suffix]*d['e_t_'+suffix]/100
        d['count_'+suffix]=100*np.log(high.where(high>0))
        d['low_'+suffix]=100*d['L1_'+suffix]/total
    x=d.reset_index()
    b=x.copy()
    b.year-=5
    z=x.merge(b,on=keys,suffixes=('_early','_later'))
    output=[]
    for field in ['high','highpop','low','e_t','u_t','count']:
        early=field+'_20_early'
        late=field+'_25_later'
        z[field+'_early']=z[early]
        z[field+'_late']=z[late]
        z[field+'_change']=z[late]-z[early]
        z[field+'_age']=z[early]-z[field+'_25_early']
        z[field+'_period']=z[field+'_25_later']-z[field+'_25_early']
        for scope,v in [('all',z),('pre2020',z[z.year<=2014]),('peers',z[z.code.isin(peers)]),
                        ('nonoverlap',z[z.year.mod(5).eq(0)])]:
            a=v.dropna(subset=[field+'_'+k for k in ['early','late','change','age','period']])
            g=a.groupby('code')[[field+'_'+k for k in ['early','late','change','age','period']]].mean()
            n=len(g)
            if n<5:continue
            y=g[field+'_change']
            m=t.ppf(.975,n-1)*y.std()/np.sqrt(n)
            output.append(dict(scope=scope,field=field,countries=n,windows=len(a),early=g[field+'_early'].mean(),
                    late=g[field+'_late'].mean(),change=y.mean(),low=y.mean()-m,high=y.mean()+m,
                    age=g[field+'_age'].mean(),period=g[field+'_period'].mean(),rising=y.gt(0).sum(),
                    p=2*t.sf(abs(y.mean()/(y.std()/np.sqrt(n))),n-1)))
    out=pd.DataFrame(output)
    for _,v in out.groupby('scope'):out.loc[v.index,'holm']=adjust(v.copy()).holm
    out.to_csv(root/'age_jobs.csv',index=False,float_format='%.8g')
    print(out.query("scope=='all'").round(2).to_string(index=False))
def students():
    d=pd.read_csv(root.parent/'youth-students'/'rates.csv.gz')
    d=d[d.age.isin(['20-24','25-29'])&d.code.ne('USA')]
    d['band']=d.age.str[:2]
    c=['student_share','active_NO','active_YES','active_TOTAL','employed_NO','employed_YES','employed_TOTAL','u_NO','u_TOTAL']
    a=d.pivot(index=keys,columns='band',values=c)
    a.columns=[k+'_'+g for k,g in a.columns]
    x=source().set_index(keys).join(a,how='inner').reset_index()
    output=[]
    for h in [3,5]:
        z=windows(x,h)
        z['predictor']=(z.m_tertiary_gross-z.tertiary_gross)/10
        z['income_change']=z.m_gdp_log-z.gdp_log
        z['adult_change']=z.m_e_older-z.e_older
        for band in ['20','25']:
            s=z['student_share_'+band]/100
            w=z['m_student_share_'+band]/100
            for measure in ['active','employed']:
                a=z[measure+'_NO_'+band]
                b=z[measure+'_YES_'+band]
                u=z['m_'+measure+'_NO_'+band]
                v=z['m_'+measure+'_YES_'+band]
                z[measure+'_mix_'+band]=(w-s)*(b+v-a-u)/2
                z[measure+'_within_'+band]=(v-b)*(w+s)/2+(u-a)*(1-(w+s)/2)
        for name in ['student_share','active_TOTAL','active_NO','employed_TOTAL','employed_NO','u_TOTAL','u_NO']:
            z[name+'_change']=(z['m_'+name+'_20']-z[name+'_20'])-(z['m_'+name+'_25']-z[name+'_25'])
            z[name+'_initial']=z[name+'_20']-z[name+'_25']
        for name in ['active','employed']:
            for comp in ['mix','within']:
                z[name+'_'+comp+'_change']=z[name+'_'+comp+'_20']-z[name+'_'+comp+'_25']
                z[name+'_'+comp+'_initial']=z[name+'_TOTAL_initial']
        for name in ['student_share','active_TOTAL','active_NO','employed_TOTAL','employed_NO','u_TOTAL','u_NO','active_mix','active_within','employed_mix','employed_within']:
            controls=['tertiary_gross','gdp_log','income_change','adult_change','e_older',name+'_initial']
            q=z.copy()
            q['response']=q[name+'_change']
            q=q.dropna(subset=['predictor','response','region']+controls)
            q=q.groupby(['code','year'],as_index=False).first()
            q=q[q.groupby('code').code.transform('size')>=2]
            if q.empty:continue
            r=fit(q,controls)
            if r:output.append(dict(h=h,measure=name,**r))
    out=pd.DataFrame(output)
    for _,v in out.groupby('h'):out.loc[v.index,'holm']=adjust(v.copy()).holm
    out.to_csv(root/'students.csv',index=False,float_format='%.8g')
    print(out.query('h==3').round(3).to_string(index=False))
if __name__=='__main__':
    if '--rebuild' in sys.argv:skills()
    age_jobs()
    students()
