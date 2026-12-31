"""Match labour-market changes to unemployment among students and by search duration."""
from triad import *
def search():
    raw=Path.home()/'overnight-research-local'/'massmech-ilo'/'UNE_3UNE_SEX_AGE_DUR_NB_A.csv.gz'
    z=pd.read_csv(raw,low_memory=False)
    z=z[z.sex.eq('SEX_T')&z.ref_area.ne('USA')&z.classif1.isin(['AGE_YTHBANDS_Y15-19','AGE_YTHBANDS_Y20-24'])]
    z=z[z.classif2.isin(['DUR_AGGREGATE_MGE12','DUR_AGGREGATE_MLT12','DUR_AGGREGATE_TOTAL','DUR_AGGREGATE_MLT6','DUR_AGGREGATE_MGE6LT12'])]
    z=z.pivot(index=['ref_area','source','time','classif1'],columns='classif2',values='obs_value').reset_index()
    z=z.rename(columns={'ref_area':'code','time':'year','DUR_AGGREGATE_MGE12':'long','DUR_AGGREGATE_MLT12':'short','DUR_AGGREGATE_TOTAL':'total'})
    z['short']=z.short.fillna(z.DUR_AGGREGATE_MLT6+z.DUR_AGGREGATE_MGE6LT12)
    z=z.dropna(subset=['total','long','short'])
    z=z[(z.long+z.short-z.total).abs()<=.005+.001*z.total]
    z=z.groupby(['code','year','source'])[['total','long','short']].sum(min_count=2).dropna().reset_index()
    z.to_csv(root/'duration.csv.gz',index=False,compression={'method':'gzip','mtime':0})

def evidence():
    d=pd.read_csv(root.parent/'youth-global/age_series.csv.gz')
    d=d[d.code.ne('USA')].set_index(['code','year','source'])
    a=pd.read_csv(root/'duration.csv.gz').set_index(['code','year','source']).join(d[['population_15_24','lf_15_24','u_15_24']])
    a['lf']=a.population_15_24*a.lf_15_24/100
    a=a[(100*a.total/a.lf-a.u_15_24).abs()<.15]
    a['long_rate']=100*a.long/a.lf
    a['short_rate']=100*a.short/a.lf
    a['total_rate']=100*a.total/a.lf
    students=pd.read_csv(root.parent/'youth-students/rates.csv.gz').query("age=='15-24' and code!='USA'").set_index(['code','year','source'])
    fields=['u_NO','u_YES','u_TOTAL','student_share','active_NO','employed_NO','active_YES','employed_YES']
    return [('duration',a[['long_rate','short_rate','total_rate']]),('students',students[fields])]

def main():
    if '--rebuild' in sys.argv:
        search()
    x=history(observed=True)
    terms=['during_GDP','during_adult_jobs','during_upper','during_college']
    controls=['b_'+f for f in core+sizes]+['during_'+f for f in sizes]
    rows=[]
    for name,frame in evidence():
        a=x.copy()
        for label,lag in [('b',0),('m',3)]:
            v=frame.reindex(pd.MultiIndex.from_arrays([x.code,x.year+lag,x.b_survey]))
            for col in frame.columns:a[label+'_'+col]=v[col].to_numpy()
        outcomes=[]
        for col in frame.columns:
            a['change_'+col]=a['m_'+col]-a['b_'+col]
            outcomes.append('change_'+col)
        a=a.dropna(subset=outcomes+terms+controls)
        print(name,a.code.nunique(),len(a))
        for source,z in [('all',a),('LMIC',a[a.income.ne('High income countries')])]:
            for r in estimate(z,terms,outcomes,controls):
                rows.append(dict(measure=name,scope=source,**r))
    out=pd.DataFrame(rows)
    for _,v in out.groupby(['measure','scope']):
        out.loc[v.index,'holm']=adjust(v.copy()).holm
    out.to_csv(root/'search.csv',index=False,float_format='%.8g')
    print(out.query("scope=='all' and term in ['during_adult_jobs','during_GDP']").round(3).to_string(index=False))
if __name__=='__main__':main()
