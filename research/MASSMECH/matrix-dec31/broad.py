from changes import *
def compare(z,study,stage,y,group,variants=('year','region')):
    for v in variants:did(z,study,stage,y,group,v)
def cohorts():
    h=pd.read_csv('feedback_cohorts.csv').sort_values(['code','year'])
    h['t']=h.year
    assert h.groupby('code').year.diff().dropna().eq(5).all()
    h['income']=h.base_income
    h['fertility_total']=h.post+h.early
    h['female_gap']=h.secondary-h.male_secondary
    h['primary_gap']=h.primary-h.male_primary
    g=h.groupby('code')
    for exp in ['primary','secondary','male_primary','male_secondary','post','early','fertility_prior']:
        for cutoff in ([50,80] if exp not in ['post','early','fertility_prior'] else ([3,2] if exp!='early' else [1])):
            direction=1 if exp not in ['post','early','fertility_prior'] else -1
            delta=(h[exp]-cutoff)*direction
            previous=delta.groupby(h.code).shift(1)
            nxt=delta.groupby(h.code).shift(-1)
            crossed=(delta>=0)&(previous<0)&(nxt>=0)
            prior_crossing=(delta>=0).groupby(h.code).cummax().groupby(h.code).shift(1,fill_value=False)
            available=(previous<0)&(~prior_crossing)&nxt.notna()&((delta<0)&(nxt<0)|crossed)
            z=h[['code','t','region','income']].copy()
            z['treated']=crossed
            for y in ['post','early','lifetime','fertility_total','primary','secondary','male_primary','male_secondary','lower','upper','primary_gap','female_gap']:
                if exp==y or (exp in ['post','early'] and y in ['fertility_total','lifetime']):continue
                z['base']=g[y].shift(1)
                z['pre']=g[y].shift(1)-g[y].shift(2)
                # Equal five-year differences immediately before and after the crossing.
                z['post']=g[y].shift(-1)-h[y]
                for group,ok in [('all',available),('near',available&(previous.abs()<= (20 if direction==1 else 1)))]:
                    compare(z[ok],exp+'_'+str(cutoff),'cohort',y,group,('year','region','matched') if group=='all' and y in ['post','early','lower','upper','primary','secondary'] else ('year',))
    # A separate analysis of the cohort's schooling, childbearing and children's schooling.
    for exp,cutoff in [('primary',50),('secondary',50),('post',3),('fertility_prior',3)]:
        x=h[exp]
        sign=-1 if exp in ['post','fertility_prior'] else 1
        before=g[exp].shift(1)
        after=g[exp].shift(-1)
        ok=(before-cutoff)*sign<0
        z=h[['code','t','region','income']].copy()
        z['treated']=(x-cutoff)*sign>=0
        ok&=after.notna()
        ok&=z.treated.eq((after-cutoff)*sign>=0)
        ok&=~((x-cutoff)*sign>=0).groupby(h.code).cummax().groupby(h.code).shift(1,fill_value=False)
        for y in ['post','early','lower','upper','primary','secondary']:
            if y==exp:continue
            z['base']=g[y].shift(1)
            z['pre']=g[y].shift(1)-g[y].shift(2)
            z['post']=h[y]-g[y].shift(1)
            compare(z[ok],exp+'_'+str(cutoff),'cohort',y,'crossing_interval',('year','region'))
            z['pre']=g[y].shift(1)
            z['post']=h[y]
            compare(z[ok],exp+'_'+str(cutoff),'cohort',y,'levels',('year','region','matched'))
            z['post']=g[y].shift(-1)
            compare(z[ok],exp+'_'+str(cutoff),'cohort',y,'levels_10yr',('year','region'))
if __name__=='__main__':
    cohorts()
    finish('cohorts')
