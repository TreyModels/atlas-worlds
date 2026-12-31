"""Check whether high-skill work expands in counts or only as a proportion."""
from triad import *
raw=Path.home()/'overnight-research-local'/'massmech-ilo'
def data():
    f=raw/'EMP_5EMP_SEX_OCU_NB_A.csv.gz'
    a=pd.read_csv(f,low_memory=False)
    a=a[a.sex.eq('SEX_T') & a.classif1.isin(['OCU_ISCO08_1','OCU_ISCO08_2','OCU_ISCO08_3','OCU_ISCO08_TOTAL']) & a.ref_area.ne('USA')]
    a=a.pivot(index=['ref_area','time','source'],columns='classif1',values='obs_value').reset_index()
    a['high']=a[['OCU_ISCO08_1','OCU_ISCO08_2','OCU_ISCO08_3']].sum(axis=1,min_count=3)
    a=a.rename(columns={'ref_area':'code','time':'year','OCU_ISCO08_TOTAL':'total'})
    a=a[a.high.gt(0)&a.total.ge(a.high)&~a.source.str.startswith('XA:')]
    a.to_csv(root/'skill_survey.csv.gz',index=False,compression={'method':'gzip','mtime':0})
    return a

def compare(x,source,scope,when):
    terms=['during_GDP','during_adult_jobs']
    controls=['b_'+f for f in core+sizes]+['during_'+f for f in sizes]
    outcomes=[when+'_'+f for f in ['upper','college','youth','gap_u']]
    if scope=='prior':controls+=['prior_'+f for f in core]
    x=x.dropna(subset=outcomes+terms+controls+['during_share','during_count','during_density','during_total'])
    rows=[]
    for label in ['share','count','density','share_with_total']:
        name=label.split('_')[0]
        full=terms+['during_'+name]
        if label=='share_with_total':full+=['during_total']
        for r in estimate(x,full,outcomes,controls+['b_'+name]):
            if r['term']=='during_'+name:rows.append(dict(source=source,scope=scope,timing=when,metric=label,**r))
    return rows

def sample(src):
    x=history(observed=src=='survey',direct=src=='direct')
    if src=='survey':
        d=pd.read_csv(root/'skill_survey.csv.gz').set_index(['code','year','source'])
        for label,lag in [('b',0),('m',3)]:
            ind=pd.MultiIndex.from_arrays([x.code,x.year+lag,x.b_survey])
            v=d.reindex(ind)
            x[label+'_high']=v.high.to_numpy()
            x[label+'_total_jobs']=v.total.to_numpy()
            x[label+'_share']=100*x[label+'_high']/x[label+'_total_jobs']
    else:
        for label,lag in [('b',0),('m',3)]:
            ind=pd.MultiIndex.from_arrays([x.code,x.year+lag])
            v=economy.reindex(ind)
            x[label+'_high']=v.high_skill_jobs.to_numpy()
            x[label+'_total_jobs']=v.jobs.to_numpy()
            x[label+'_share']=x[label+'_skilled']
    for label in ['b','m']:
        x[label+'_count']=100*np.log(pd.to_numeric(x[label+'_high']))
        x[label+'_density']=x[label+'_count']-x[label+'_adult_pop']
        x[label+'_total']=100*np.log(pd.to_numeric(x[label+'_total_jobs']))
    for field in ['share','count','density','total']:
        x['during_'+field]=x['m_'+field]-x['b_'+field]
    return x

def main():
    if '--rebuild' in sys.argv:
        data()
    rows=[]
    for src in ['model','direct','survey']:
        x=sample(src)
        for scope,z in [('all',x),('LMIC',x[x.income.ne('High income countries')]),('pre2020',x[x.year<=2013]),
                        ('prior',x),('no_china',x[x.code.ne('CHN')]),('growing',x[x.during_count.gt(0)])]:
            for when in ['during','later']:
                rows+=compare(z,src,scope,when)
    d=pd.DataFrame(rows)
    for _,v in d.groupby(['source','scope','timing']):
        d.loc[v.index,'holm']=adjust(v.copy()).holm
    d.to_csv(root/'skills.csv',index=False,float_format='%.8g')
    print(d.query("scope=='all' and outcome.str.endswith('upper')",engine='python').round(3).to_string(index=False))
if __name__=='__main__':main()
