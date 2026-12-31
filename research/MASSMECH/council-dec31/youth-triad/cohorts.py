"""Link exposure to adult job availability during school to reported completion."""
from triad import *
from cohort_timing import assess,prepare
from cohort_care import averages

def align(z,d,field,period):
    yr=z.year if period==0 else z.year1
    value=np.zeros(len(z))
    for k in [3,4,5]:
        for i in range(6):
            ind=pd.MultiIndex.from_arrays([z.code,yr-k-i])
            value += np.where(z.duration>i,d[field].reindex(ind).to_numpy(),0)
    return value/(3*z.duration)

def main():
    z=averages(prepare())
    z['income']=z.code.map(base.reset_index().drop_duplicates('code').set_index('code').income)
    obs=pd.read_csv(root.parent/'youth-global/age_series.csv.gz').drop_duplicates(keys,keep=False).set_index(keys)
    for field,frame,key in [('jobs',base,'adult_jobs'),('observed_jobs',obs,'emp_adult'),('observed_youth',obs,'u_15_24'),
                            ('observed_adult',obs,'u_adult'),('skilled',base,'skilled'),('payroll',base,'wage'),
                            ('farm',base,'farm'),('urban',base,'urban'),('admin',base,'admin')]:
        for i in [0,1]:
            z[field+'_'+str(i)]=align(z,frame,key,i)
        z[field+'_change']=(z[field+'_1']-z[field+'_0'])/5
    z['adult_0']=z.adult_u_0
    z['adult_change']=(z.adult_u_1-z.adult_u_0)/5
    rows=[]
    for name,x in [('all',z),('LMIC',z[z.income.ne('High income countries')]),('same',z[z.same]),
                   ('pre2020',z[z.year1<=2019]),('fixed',z),('survey',z[z.survey_consistent]),
                   ('both',z[z.same&z.survey_consistent])]:
        obs=name in ['survey','both']
        youth='observed_youth_change' if obs else 'signal'
        jobs='observed_jobs' if obs else 'jobs'
        adult='observed_adult' if obs else 'adult'
        initial=[jobs+'_0',adult+'_0']+(['observed_youth_0'] if obs else [])
        cols=[youth,jobs+'_change',adult+'_change']
        for label,terms in [('youth',[youth]),('jobs',[jobs+'_change']),('joint',cols)]:
            for r in assess(x,label,terms,initial,fixed=name=='fixed',common=cols):
                rows.append(dict(scope=name,**r))
        if not obs:
            for k in ['skilled','payroll','farm','urban','admin']:
                for r in assess(x,k,cols+[k+'_change'],initial+[k+'_0'],fixed=name=='fixed'):
                    rows.append(dict(scope=name,**r))
    d=pd.DataFrame(rows)
    for _,v in d.groupby('scope'):
        ix=v[v.spec.eq('joint')|v.spec.eq(v.term.str.replace('_change',''))].index
        d.loc[ix,'holm']=adjust(d.loc[ix].copy()).holm
    d.to_csv(root/'cohorts.csv',index=False,float_format='%.8g')
    print(d.query("spec=='joint' or (scope=='all' and spec==term.str.replace('_change',''))",engine='python').round(3).to_string(index=False))
if __name__=='__main__':main()
