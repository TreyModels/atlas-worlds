"""Three-way comparison with population exposure, schooling and labour-market timing."""
from secondary import *
def compare(x,mode,scope):
    controls=['age_gap','gdp_log','income_change','e_older','adult_change']
    if mode=='model':x['predictor']=(x.m_upper_completion-x.upper_completion)/10
    else:x['predictor']=(x.m_reported-x.reported)/10
    controls+=['upper_completion' if mode=='model' else 'reported']
    if scope=='fixed_length':controls+=['gap']
    if scope=='macro':
        x['change_adult_u']=x.m_u_older-x.u_older
        x['change_youth_pop']=100*np.log(x.m_population_20_24/x.population_20_24)
        controls+=['u_older','change_adult_u','change_youth_pop']
    if scope=='trend':
        x['lag_gap']=x.age_gap-x.p_age_gap
        controls+=['lag_gap']
    fields=['age_gap','u_t_20','u_t_25','u_older','u_15_19','e_t_20','e_t_25','p_t_20','p_t_25','degree_gap','graduate_age_gap','secondary_age_gap']
    rows=[]
    for f in fields:
        q=x.copy()
        q['response']=q['m_'+f]-q[f]
        q=q.dropna(subset=controls+['response','predictor','region'])
        if q.empty:continue
        q=q[q.groupby('code').code.transform('size').ge(2)]
        if q.empty:continue
        r=fit(q,controls,check='region_year' if scope=='region' else 'main')
        if r:rows.append(dict(mode=mode,scope=scope,target=f,**r))
    return rows

def sample():
    x=source()
    c=pd.read_csv(root.parent/'completion'/'uis.csv')
    c=c[c.stage.eq('upper')][['code','year','reported','program']]
    x=x.merge(c,on=['code','year'],how='left')
    rows=[]
    for h in [3,4,5,6]:
        z=windows(x,h)
        z['gap']=h
        z['income_change']=z.m_gdp_log-z.gdp_log
        z['adult_change']=z.m_e_older-z.e_older
        z=z.dropna(subset=['age_gap','m_age_gap','e_older','adult_change','gdp_log','income_change','region','reported','m_reported'])
        rows.append(z)
    a=pd.concat(rows).sort_values(['code','year','gap','source'])
    a=a.drop_duplicates(['code','year'])
    return a

def main():
    a=sample()
    rows=[]
    for scope,z in [('all',a),('same_program',a[a.program.eq(a.m_program)]),
                    ('pre2020',a[a.year+a.gap<2020]),('LMIC',a[a.income_group.ne('High income countries')]),
                    ('macro',a),('region',a),('fixed_length',a),('trend',a),
                    ('small',a[(a.m_reported-a.reported).abs()<10]),
                    ('no_large_gap',a[(a.m_age_gap-a.age_gap).abs()<10]),
                    ('improving',a[a.m_reported>a.reported]),('no_overlap',a[a.year.mod(6).eq(0)])]:
        rows+=compare(z.copy(),'survey',scope)
    for name in ['survey','model']:
        rows+=compare(a.dropna(subset=['upper_completion','m_upper_completion']).copy(),name,'matched')
    r=pd.DataFrame(rows)
    for _,g in r.groupby(['mode','scope']):
        r.loc[g.index,'holm']=adjust(g.copy()).holm
    r.to_csv(root/'validation.csv',index=False,float_format='%.8g')
    print(r.query("target=='age_gap' or scope=='all'")[['scope','mode','target','countries','windows','estimate','low','high','holm']].round(2).to_string(index=False))
if __name__=='__main__':main()
