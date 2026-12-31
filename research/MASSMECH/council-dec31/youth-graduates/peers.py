from data import *
from scipy.stats import t, spearmanr
import json
def counts():
    p=root.parent.parent/'council-dec30'/'graduates'/'data'/'grad02.json'
    d=json.loads(p.read_text())
    categories=[list(d['dimension'][k]['category']['index']) for k in d['id']]
    cells=[]
    for key,val in d['value'].items():
        indices=np.unravel_index(int(key),d['size'])
        selected=[labels[i] for labels,i in zip(categories,indices)]
        if selected[3]!='TOTAL' or selected[-1] not in ['2019','2023']:continue
        code={'AT':'AUT','DE':'DEU','CH':'CHE','IS':'ISL','NO':'NOR','RO':'ROU','UK':'GBR'}.get(selected[-2])
        if code:cells.append((code,int(selected[-1]),val))
    v=pd.DataFrame(cells,columns=['code','year','graduates'])
    chinese=pd.read_csv(root.parent/'china-degrees'/'graduates.csv').query('year in [2019,2023]')
    for r in chinese.itertuples():
        v.loc[len(v)]=['CHN',r.year,r.short_graduates+r.academic_bachelor+r.vocational_bachelor+r.graduate_degrees]
    v.to_csv(root/'counts.csv',index=False)
    return v.pivot(index='code',columns='year',values='graduates')
def records():
    x=histories()
    c=counts()
    for yr in [2019,2023]:x['grad'+str(yr)]=x.code.map(c[yr])
    x['grad_growth']=100*np.log(x.grad2023/x.grad2019)
    x['grad_density']=100*(x.grad2023/np.exp(x.m_youth_log/100)-x.grad2019/np.exp(x.b_youth_log/100))
    x['adult_gap_2019']=x.b_youth-x.b_adult
    x['adult_gap_2023']=x.m_youth-x.m_adult
    x['school_count_proxy']=x.completion_proxy
    cols=['code','income','b_youth','m_youth','during_youth','b_adult','m_adult','adult_gap_2019','adult_gap_2023','during_gap_u','during_GDP','during_adult_jobs','b_upper_completion','m_upper_completion','completion','school_count_proxy','degree2019','degree2023','degree','flag2019','flag2023','grad2019','grad2023','grad_growth','grad_density','wage_emp2019','wage_emp2023','wage_emp','payroll_density2019','payroll_density2023','payroll_density','farm_jobs_share','high_skill_jobs_share','public_admin_jobs_share']
    x[cols].to_csv(root/'peers.csv',index=False,float_format='%.8g')
    return x
def model(z,predictors,controls,case):
    cols=predictors+controls
    z=z.dropna(subset=cols+['during_youth'])
    c=z[z.code.eq('CHN')]
    if c.empty:return []
    x=z[z.code.ne('CHN')]
    if len(x)<len(cols)+4:return []
    design=np.column_stack([np.ones(len(x)),x[cols].to_numpy(float)])
    y=x.during_youth.to_numpy(float)
    b=np.linalg.lstsq(design,y,rcond=None)[0]
    fit=design@b
    residual=y-fit
    df=len(x)-len(b)
    var=residual@residual/df
    inverse=np.linalg.inv(design.T@design)
    v=np.r_[1,c[cols].iloc[0].to_numpy(float)]
    actual=float(c.during_youth.iloc[0])
    predicted=v@b
    contrast=np.zeros(len(b))
    contrast[1:1+len(predictors)]=(v[1:1+len(predictors)]-design[:,1:1+len(predictors)].mean(axis=0))
    contribution=contrast@b
    width=t.ppf(.975,df)*np.sqrt(var*(contrast@inverse@contrast))
    alt=[]
    for j in range(len(x)):
        mask=np.arange(len(x))!=j
        alt.append(contrast@np.linalg.lstsq(design[mask],y[mask],rcond=None)[0])
    return [dict(case=case,signal='+'.join(predictors),controls='+'.join(controls),peers=len(x),
                 slope=b[1],second=b[2] if len(predictors)>1 else np.nan,
                 rank_correlation=spearmanr(x[predictors[0]],y).statistic,
                 china=actual,fitted=predicted,contribution=contribution,low=contribution-width,high=contribution+width,
                 omit_min=min(alt),omit_max=max(alt),omit_mongolia=alt[list(x.code).index('MNG')] if 'MNG' in x.code.values else np.nan)]
def run():
    x=records()
    rows=[]
    for label,z in [('all',x),('no_mongolia',x[x.code.ne('MNG')])]:
        for cols in [['degree'],['completion'],['school_count_proxy'],['degree','completion'],['grad_growth'],['grad_density'],['wage_emp'],['payroll_density']]:
            for controls in [[],['during_GDP','during_adult_jobs']]:
                rows+=model(z,cols,controls,label)
    d=pd.DataFrame(rows)
    d.to_csv(root/'estimates.csv',index=False,float_format='%.8g')
    print(d.query("case=='all'").round(2).to_string(index=False))
    print(x[['code','grad2019','grad2023','grad_growth','grad_density']].dropna().round(2))
    print('gap',x[['adult_gap_2019','adult_gap_2023','during_gap_u']].agg(['min','median','max']))
if __name__=='__main__':run()
