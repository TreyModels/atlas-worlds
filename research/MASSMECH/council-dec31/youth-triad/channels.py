"""Separate economic signals, job composition and participation."""
from triad import *
from scipy.stats import false_discovery_control

def channels(x,scope,when):
    outputs=[when+'_'+f for f in ['youth','adult','gap_u','employed','participation','jobless','upper','college']]
    terms=['during_GDP','during_adult_jobs','during_upper','during_college']
    controls=['b_'+f for f in core+sizes]+['during_'+f for f in sizes]
    if scope=='prior':controls+=['prior_'+f for f in core]
    if when=='later':terms+=['during_youth']
    z=x.dropna(subset=terms+controls+outputs)
    rows=[]
    for label,t in [('output',['during_GDP']),('jobs',['during_adult_jobs']),('economy',terms[:2]),('together',terms)]:
        for res in estimate(z,t,[y for y in outputs if y not in t],controls):
            rows.append(dict(scope=scope,when=when,spec=label,**res))
    return rows

def structure(x,scope):
    outputs=['during_youth','during_gap_u','during_upper','during_college']
    controls=['b_'+f for f in core+sizes]+['during_'+f for f in sizes]
    terms=['during_GDP','during_adult_jobs']
    rows=[]
    for name in extra:
        a=x.copy()
        if name in ['formal','pay','observed_wage','observed_farm','observed_jobs']:
            a=a[a.b_observed_source.eq(a.m_observed_source)]
        for z in estimate(a,terms+['during_'+name],outputs,controls+['b_'+name]):
            if z['term']=='during_'+name:
                rows.append(dict(scope=scope,**z))
    return rows

def decomposition():
    # Exact identity: U = 100 - 100 E / L. Average both orders of substitution.
    x=history()
    a,b=x.b_participation,x.m_participation
    e,f=x.b_employed,x.m_employed
    x['employment_term']=-50*(f-e)*(1/a+1/b)
    x['participation_term']=50*(f+e)*(1/a-1/b)
    x['implied']=x.employment_term+x.participation_term
    z=x.dropna(subset=['during_youth','during_adult','implied','during_GDP','during_upper','during_college'])
    z=z[(z.implied-z.during_youth).abs()<.1]
    rows=[]
    for label,v in [('all',z),('LMIC',z[z.income.ne('High income countries')]),('China',z[z.code.eq('CHN')])]:
        for desc,w in [('rise',v[v.during_youth>0]),('rise3',v[v.during_youth>=3]),('fall',v[v.during_youth<0])]:
            if w.empty:continue
            d=w.groupby('code')[['during_youth','employment_term','participation_term','during_GDP','during_adult','during_upper','during_college']].mean()
            rows.append(dict(scope=label,case=desc,countries=len(d),windows=len(w),**d.mean().to_dict()))
    pd.DataFrame(rows).to_csv(root/'decomposition.csv',index=False,float_format='%.8g')

def main():
    h=history()
    rows=[]
    jobs=[]
    for scope,x in [('all',h),('LMIC',h[h.income.ne('High income countries')]),('direct',history(direct=True)),
                    ('survey',history(observed=True)),('prior',h),('pre2020',h[h.year<=2013]),('gap',history(gap=1))]:
        for when in ['during','later']:
            rows+=channels(x,scope,when)
        if scope in ['all','LMIC','direct']:jobs+=structure(x,scope)
    result=pd.DataFrame(rows)
    for _,v in result.groupby(['scope','when','spec']):
        result.loc[v.index,'holm']=adjust(v.copy()).holm
    result.to_csv(root/'channels.csv',index=False,float_format='%.8g')
    j=pd.DataFrame(jobs)
    for _,v in j.groupby('scope'):
        j.loc[v.index,'holm']=adjust(v.copy()).holm
    j.to_csv(root/'structure.csv',index=False,float_format='%.8g')
    decomposition()
    print(result.query("scope=='all' and when=='during' and spec=='economy'").round(3).to_string(index=False))
    print(j.query("scope=='all' and outcome=='during_youth'").round(3).to_string(index=False))

if __name__=='__main__':main()
