"""Compare changes in graduate supply with changes in age and education gaps."""
from cohort import *
from timing import panel,fit
def source():
    d=inputs().set_index(keys)
    a=pd.read_csv(root.parent/'youth-graduates'/'attainment.csv.gz')
    a=a[a.age.isin(['20-24','25-29']) & a.edu.isin(['TOTAL','ADV','INT'])]
    a['key']=a.age.str[:2]+'_'+a.edu
    q=a.pivot(index=keys,columns='key',values='POP_3WAP')
    for band in ['20','25']:
        total=q[band+'_TOTAL']
        d['grad'+band]=100*q[band+'_ADV']/total
        d['secondary'+band]=100*(q[band+'_ADV']+q[band+'_INT'])/total
        d['gradcount'+band]=100*np.log(q[band+'_ADV'].where(q[band+'_ADV']>0))
        d['size'+band]=100*np.log(total.where(total>0))
    d['age_gap']=d.u_t_20-d.u_t_25
    d['adult_gap']=d.u_t_20-d.u_older
    d['degree_gap']=d.u_a_20-d.u_i_20
    d['graduate_age_gap']=d.u_a_20-d.u_a_25
    d['secondary_age_gap']=d.u_i_20-d.u_i_25
    d['employed_gap']=d.e_t_20-d.e_t_25
    d['participation_gap']=d.p_t_20-d.p_t_25
    p=panel.set_index(['code','year'])[['region','income_group','gdp_log','upper_completion','tertiary_gross','adult_u']]
    p=p.join(pd.read_csv(root.parent/'youth-graduates'/'degree.csv').set_index(['code','year'])[['degree_rate']])
    d=d.join(p,on=['code','year'])
    d=d[d.grad20.between(0,100)|d.degree_rate.notna()|d.upper_completion.notna()]
    return d.reset_index()

def windows(x,h):
    z=x.copy()
    for label,delay in [('m',h),('f',2*h),('p',-h)]:
        a=x.copy()
        a.year-=delay
        z=z.merge(a.add_prefix(label+'_').rename(columns={label+'_'+f:f for f in keys}),on=keys,how='left')
    return z

def test(d,signal,target,when,scope,h):
    a=d.copy()
    a['predictor']=(a['m_'+signal]-a[signal])/10
    a['response']=a['m_'+target]-a[target] if when=='same' else a['f_'+target]-a['m_'+target]
    a['income_change']=a.m_gdp_log-a.gdp_log
    a['adult_change']=a.m_e_older-a.e_older
    a['size_change']=a.m_size20-a.size20
    controls=[signal,target,'gdp_log','income_change','e_older','adult_change']
    if signal.startswith(('grad','secondary')):controls+=['size20','size_change']
    if scope=='prior':
        a['prior']=a[target]-a['p_'+target]
        controls+=['prior']
    if scope=='LMIC':a=a[a.income_group.ne('High income countries')]
    if scope=='pre2020':a=a[a.year+(h if when=='same' else 2*h)<2020]
    if scope=='nonoverlap':a=a[a.year.mod(2*h).eq(0)]
    if scope=='peers':a=a[a.code.isin(peers)]
    a=a.dropna(subset=controls+['predictor','response','region'])
    a=a.groupby(['code','year'],as_index=False).first()
    a=a[a.groupby('code').code.transform('size')>=2]
    if a.empty:return None
    r=fit(a,controls)
    if r:return dict(h=h,scope=scope,when=when,signal=signal,target=target,**r)

def run():
    a=source()
    rows=[]
    for h in [3,5]:
        d=windows(a,h)
        for signal in ['grad20','secondary20','degree_rate','upper_completion','tertiary_gross','gradcount20']:
            for target in ['age_gap','adult_gap','degree_gap','graduate_age_gap','secondary_age_gap','employed_gap','participation_gap','u_a_20','u_i_20']:
                for when in ['same','later']:
                    for scope in ['all','LMIC','prior','pre2020','nonoverlap','peers']:
                        if scope!='all' and target not in ['age_gap','adult_gap','degree_gap','graduate_age_gap']:continue
                        v=test(d,signal,target,when,scope,h)
                        if v:rows.append(v)
    r=pd.DataFrame(rows)
    for _,v in r.groupby(['h','scope']):
        r.loc[v.index,'holm']=adjust(v.copy()).holm
    r.to_csv(root/'exposure.csv',index=False,float_format='%.8g')
    print(r.query("scope=='all' and h==3 and when=='same' and target in ['age_gap','adult_gap','degree_gap','graduate_age_gap']")[['signal','target','countries','estimate','low','high','holm']].round(2).to_string(index=False))
    print(r.query("scope=='all' and holm<.05")[['signal','target','h','when','countries','estimate','low','high','holm']].round(3).to_string(index=False))
if __name__=='__main__':run()
