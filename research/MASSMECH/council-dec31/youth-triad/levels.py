"""Check the starting-schooling interaction against labour market composition and sample changes."""
from triad import *
def run(scope,x):
    controls=['b_'+f for f in core+sizes]+['during_'+f for f in sizes]
    terms=['during_GDP','during_adult_jobs','during_upper','during_college']
    rows=[]
    for level in ['upper','college']:
        for check,mods in [('plain',[level]),('income',[level,'GDP']),
                           ('labour',[level,'youth','adult','participation','adult_jobs']),
                           ('structure',[level,'GDP','youth','adult','participation','adult_jobs','farm','wage','urban']),
                           ('both_schooling',['upper','college'])]:
            a=x.copy()
            targets=['during_youth','during_gap_u','during_jobless']
            factors=controls+['b_'+m for m in mods if 'b_'+m not in controls]
            a=a.dropna(subset=targets+terms+factors).copy()
            if a.code.nunique()<12:continue
            a['log_youth_change']=100*np.log(a.m_youth/a.b_youth)
            if check=='plain':
                a=a.dropna(subset=['log_youth_change'])
                targets+=['log_youth_change']
            interactions=[]
            for m in mods:
                multiplier=(a['b_'+m]-a['b_'+m].mean())/10
                for v in ['during_adult_jobs','during_GDP']:
                    key=v+'_'+m
                    a[key]=multiplier*a[v]
                    interactions.append(key)
            for r in estimate(a,terms+interactions,targets,factors):
                if r['term']=='during_adult_jobs_'+level:
                    rows.append(dict(scope=scope,check=check,level=level,**r))
    return rows

if __name__=='__main__':
    x=history()
    obs=history(observed=True)
    sample=obs.dropna(subset=['during_youth','during_adult_jobs','during_adult','during_upper','during_college'])
    models=x.merge(sample[['code','year']],on=['code','year'])
    rows=[]
    for scope,z in [('all',x),('survey',obs),('matched_model',models),('LMIC',x[x.income.ne('High income countries')]),
                    ('pre2020',x[x.year<=2013]),('no_china',x[x.code.ne('CHN')])]:
        rows+=run(scope,z)
    d=pd.DataFrame(rows)
    for _,v in d.groupby('scope'):
        d.loc[v.index,'holm']=adjust(v.copy()).holm
    d.to_csv(root/'levels.csv',index=False,float_format='%.8g')
    print(d.query("outcome=='during_youth' and scope in ['all','survey','matched_model','LMIC']").round(3).to_string(index=False))
