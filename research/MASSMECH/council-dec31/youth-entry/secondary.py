"""Check timing, source and influence on the upper-secondary result."""
from exposure import *
from scipy.stats import t
def controls(x,sig):
    a=x.copy()
    a['predictor']=(a['m_'+sig]-a[sig])/10
    a['income_change']=a.m_gdp_log-a.gdp_log
    a['adult_change']=a.m_e_older-a.e_older
    terms=[sig,'age_gap','gdp_log','income_change','e_older','adult_change']
    return a,terms

def check(a,terms,label,method='main'):
    cols=['u_t_20','u_t_25','u_older','age_gap','u_i_20','u_a_20','u_i_25','u_a_25','e_t_20','e_t_25','p_t_20','p_t_25']
    rows=[]
    for col in cols:
        x=a.copy()
        x['response']=x['m_'+col]-x[col]
        v=x.dropna(subset=terms+['predictor','response','region'])
        v=v.groupby(['code','year'],as_index=False).first()
        v=v[v.groupby('code').code.transform('size')>=2]
        if v.empty:continue
        r=fit(v,terms,check=method)
        if r:rows.append(dict(scope=label,target=col,**r))
    return rows

def observed(x):
    c=pd.read_csv(root.parent/'completion'/'uis.csv')
    c=c[c.stage.eq('upper')][['code','year','reported','program']]
    x=x.merge(c,on=['code','year'],how='left')
    rows=[]
    for h in [3,4,5,6]:
        y=windows(x,h)
        a,terms=controls(y,'reported')
        a['model_signal']=(a.m_upper_completion-a.upper_completion)/10
        a['response']=a.m_age_gap-a.age_gap
        rows.append(a.dropna(subset=terms+['predictor','response','region']))
    z=pd.concat(rows)
    z=z.drop_duplicates(['code','year','source','m_reported'])
    for name,v in [('reported',z),('reported_same',z[z.program.eq(z.m_program)]),
                   ('matched_reported',z.dropna(subset=['model_signal'])),
                   ('matched_model',z.dropna(subset=['model_signal']))]:
        v=v.copy()
        if name=='matched_model':
            v['predictor']=v.model_signal
            v['reported']=v.upper_completion
        v=v.groupby(['code','year'],as_index=False).first()
        v=v[v.groupby('code').code.transform('size')>=2]
        if v.code.nunique()<12:continue
        r=fit(v,terms)
        if r:yield dict(scope=name,target='age_gap',**r)

def main():
    x=source()
    a,terms=controls(windows(x,3),'upper_completion')
    a=a.dropna(subset=terms+['predictor','age_gap','m_age_gap','region'])
    a=a.groupby(['code','year'],as_index=False).first()
    a=a[a.groupby('code').code.transform('size')>=2]
    rows=check(a,terms,'main')
    for name,z in [('no_china',a[a.code.ne('CHN')]),('small_changes',a[a.predictor.abs()<.5]),
                   ('same_sign',a[a.predictor.gt(0)]),('pre2020',a[a.year<=2016]),
                   ('no_large_unemployment',a[(a.m_age_gap-a.age_gap).abs()<10]),
                   ('LMIC',a[a.income_group.ne('High income countries')])]:
        rows+=check(z,terms,name)
    rows+=check(a,terms,'region_year','region_year')
    c=a.dropna(subset=['p_age_gap','p_upper_completion']).copy()
    c['prior']=c.age_gap-c.p_age_gap
    c['prior_school']=c.upper_completion-c.p_upper_completion
    rows+=check(c,terms+['prior','prior_school'],'past')
    # Drop one country at a time. Freeze the original comparison and the controls.
    z=a.copy()
    z['response']=z.m_age_gap-z.age_gap
    out=[]
    for code in z.code.unique():
        r=fit(z[z.code.ne(code)],terms)
        if r:out.append(dict(omitted=code,**r))
    pd.DataFrame(out).to_csv(root/'influence.csv',index=False,float_format='%.8g')
    rows+=list(observed(x))
    # Shift the school series back four years to the approximate completion date.
    b=x.copy()
    v=panel.set_index(['code','year']).upper_completion
    b['aligned']=v.reindex(pd.MultiIndex.from_arrays([b.code,b.year+4])).to_numpy()
    aligned,ctrl=controls(windows(b,3),'aligned')
    rows+=check(aligned,ctrl,'aligned')
    r=pd.DataFrame(rows)
    for _,g in r.groupby('scope'):
        r.loc[g.index,'holm']=adjust(g.copy()).holm
    r.to_csv(root/'secondary.csv',index=False,float_format='%.8g')
    print(r.query("scope=='main' or target=='age_gap'")[['scope','target','countries','windows','estimate','low','high']].round(2).to_string(index=False))
    print(pd.DataFrame(out).sort_values('estimate').head(3)[['omitted','estimate']])
if __name__=='__main__':main()
