from follow import *
from scipy.stats import t as student
from scipy.stats import false_discovery_control
folder=Path('screen')
def timepath(k):
    return [shift(lvl(k),j) for j in [-6,-3,0,3,6]]
def growth(k):
    x=timepath(k)
    return [x[1]-x[0],x[2]-x[1],x[4]-x[3]]
def paired():
    # Exact same observation masks and folds for the three accounting terms.
    y0=col('primary_age')
    x=arm(y0)
    for mode in ['full','simple','LMIC','single','early','late','matchprior']:
        path=timepath('gdp_pc')
        pop=timepath('population')
        valid=np.isfinite(x)&np.isfinite(np.array(path+pop)).all(0)
        if mode=='LMIC':valid&=raw('lmic')
        if mode=='single':valid&=~pd.Series(valid).groupby(p.country).cummax().groupby(p.country).shift(1,fill_value=False).to_numpy()
        if mode=='early':valid&=raw('year')<=2009
        if mode=='late':valid&=raw('year')>2009
        valid[valid]=pd.DataFrame(dict(t=x[valid],year=raw('year')[valid])).groupby('year').t.transform('nunique').eq(2).to_numpy()
        z=p.loc[valid].copy()
        codes=z.country.to_numpy()
        arm0=x[valid]
        years=z.year.to_numpy()
        fold=pd.util.hash_pandas_object(pd.Series(codes),index=False).to_numpy()%5
        w=1/pd.Series(codes).groupby(codes).transform('size').to_numpy()
        early,pre,post=growth('gdp_pc')
        mat=np.column_stack([path[0],early,raw('year'),lvl('gdp_pc'),lvl('fertility'),lvl('urban'),lvl('population')])
        if mode!='simple':mat=np.column_stack([mat,lvl('wage_emp'),lvl('electricity'),lvl('dpt'),col('gdp_pc',before),col('fertility',before),col('urban',before),pd.get_dummies(p.region).to_numpy()])
        if mode=='matchprior':mat=np.column_stack([mat,pre,lvl('gdp_pc')])
        vectors=[]
        for name,vals in [('GDP per person',path),('Population',pop),('Total GDP proxy',[a+b for a,b in zip(path,pop)])]:
            a0,b0,c0=vals[1]-vals[0],vals[2]-vals[1],vals[4]-vals[3]
            prediction=fit(mat[valid],arm0,0,a0[valid],b0[valid],c0[valid],fold)
            e=np.clip(prediction[:,0],.05,.95)
            scoreweight=w*(arm0-(1-arm0)*e/(1-e))
            wt=w*arm0
            residual=(c0-b0)[valid]-prediction[:,1]
            est=scoreweight@residual/wt.sum()
            vec=pd.Series((scoreweight*residual-wt*est)/wt.sum()).groupby(codes).sum().to_numpy()
            se=np.sqrt(np.dot(vec,vec)*len(vec)/(len(vec)-1))
            nt=len(set(codes[arm0==1]))
            nc=len(set(codes[arm0==0]))
            q=student.ppf(.975,min(nt,nc)-1)
            vectors.append(est)
            result.append(dict(mode=mode,outcome=name,treated=nt,controls=nc,did=est,lo=est-q*se,hi=est+q*se,p=2*student.sf(abs(est/se),min(nt,nc)-1)))
        assert np.isclose(vectors[0]+vectors[1],vectors[2])
result=[]
paired()
f=pd.DataFrame(result)
adjust(f)
f.to_csv(folder/'gdp.csv',index=False)
print(f[['mode','outcome','did','lo','hi','holm_all']].round(3).to_string(index=False))
# Independent check of upper completion with the observed survey series in calendar years.
def intervals():
    h=pd.read_csv('review/wealth_input.csv.gz')
    v=pd.read_csv(Path.home()/'overnight-research-local/upper-secondary-mechanisms-dec26/wide_apr2026.csv',encoding='latin1',low_memory=False)
    v=v.query("category=='Total' and survey in ['DHS','MICS']").copy()
    v=v.rename(columns={'iso_code':'code','survey':'program'})
    v['rate']=100*v.comp_upsec_2029_m.where(v.comp_upsec_2029_no>=50)
    v=v.dropna(subset=['rate']).sort_values(['code','year','program']).drop_duplicates(['code','year'])
    z=p.rename(columns={'country':'code'})[['code','year','upper_gross','upper_completion','region','income_base']].copy()
    z['treatment']=flag((col('upper_gross',before)>3)&(abs(col('upper_gross'))<=3),(col('upper_gross',before)>3)&(col('upper_gross')>3))
    z['prior']=col('upper_gross',before)
    z=z.dropna(subset=['treatment'])
    for name,frame in [('same survey program',v),('mixed programs',v)]:
        for width in [1,2,3]:
            q=z[['code','year','region','treatment']].copy()
            for key,lag in [('earlier',-3),('baseline',0),('end',3),('later',6)]:
                dates=q[['code','year']].copy()
                dates['target']=dates.year+lag
                temp=dates.merge(frame[['code','year','rate','program']].rename(columns={'year':'observed'}),on='code')
                temp['dist']=abs(temp.target-temp.observed)
                temp=temp[temp.dist<=width].sort_values(['dist','observed']).drop_duplicates(['code','year'])
                q=q.merge(temp[['code','year','rate','observed','program']].rename(columns={'rate':key,'observed':key+'_year','program':key+'_prog'}),on=['code','year'],how='left')
            q['arm']=q.treatment
            for k1,k2 in [('baseline','later'),('end','later')]:
                good=(q[k2+'_year']>q[k1+'_year'])&(q[k1+'_year']<=q.year+3)&(q[k2+'_year']>q.year+3)
                if name=='same survey program':good&=q[k1+'_prog']==q[k2+'_prog']
                q['pre']=q[k1]
                q['post']=q[k2]
                test(11,name+' ±'+str(width)+' '+k1+' to '+k2,q[good],'pp',kind='survey')
    pd.DataFrame(results).to_csv(folder/'survey_check.csv',index=False)
    pd.DataFrame(audit).to_csv(folder/'survey_support.csv',index=False)
    print(len(results),len(audit))
intervals()
