"""Do enrolment, existing schooling and youth cohort size moderate job-market changes?"""
from triad import *
def test(z,scope):
    controls=['b_'+f for f in core+sizes]+['during_'+f for f in sizes]
    a=['during_GDP','during_adult_jobs','during_upper','during_college']
    targets=['during_youth','during_gap_u','during_employed','during_participation']
    z=z.dropna(subset=controls+a+targets).copy()
    rows=[]
    for moderator in ['during_upper','during_college','b_upper','b_college','during_youth_log']:
        x=z.copy()
        x['modifier']=(x[moderator]-x[moderator].mean())/10
        x['jobs_interaction']=x.during_adult_jobs*x.modifier
        x['gdp_interaction']=x.during_GDP*x.modifier
        for r in estimate(x,a+['jobs_interaction','gdp_interaction'],targets,controls):
            if r['term'].endswith('_interaction'):
                rows.append(dict(scope=scope,moderator=moderator,**r))
    return rows

if __name__=='__main__':
    x=history()
    rows=[]
    for label,z in [('all',x),('LMIC',x[x.income.ne('High income countries')]),('survey',history(observed=True)),
                    ('direct',history(direct=True)),('pre2020',x[x.year<=2013])]:
        rows+=test(z,label)
    d=pd.DataFrame(rows)
    for _,v in d.groupby('scope'):
        d.loc[v.index,'holm']=adjust(v.copy()).holm
    d.to_csv(root/'interactions.csv',index=False,float_format='%.8g')
    print(d.query("scope=='all' and outcome=='during_youth' or holm<.05").round(3).to_string(index=False))
