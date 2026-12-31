"""Check ages, alternative labour sources, and whether the signal survives matching the sample."""
import pandas as pd
import numpy as np
from cohort_timing import prepare, assess, root, loc, aligned, fit
from timing import adjust
from pathlib import Path

raw=Path.home()/'overnight-research-local'/'massmech-ilo'


def averages(x):
    h=pd.read_csv(root/'direct.csv.gz').set_index(['code','year'])
    h['excess']=h.youth_u-h.adult_u
    h['unemployed_pop']=h.youth_u*h.youth_lfp/100
    h['no_job']=100-h.youth_emp
    stack=pd.read_csv(root/'age_series.csv.gz')
    fields=['u_15_19','u_20_24','u_25_29','u_15_24','u_adult','lf_15_19','lf_20_24','lf_15_24']
    stack=stack[['code','year','source']+fields]
    d=stack.dropna(subset=fields[:4]).drop_duplicates(['code','year'],keep=False).set_index(['code','year'])
    z=x.copy()
    for period in [0,1]:
        year=z.year if period==0 else z.year1
        idx=[pd.MultiIndex.from_arrays([z.code,year-k-i]) for k in [3,4,5] for i in range(6)]
        for series,items,prefix in [(h,['youth_u','adult_u','excess','youth_emp','unemployed_pop','no_job'],'direct_'),
                                    (d,fields,'survey_')]:
            for name in items:
                total=np.zeros(len(z))
                for ii,key in enumerate(idx):
                    values=series[name].reindex(key).to_numpy()
                    total+=np.where(z.duration>ii%6,values,0)
                z[prefix+name+'_'+str(period)]=total/(3*z.duration)
        # Require all observation years to use one ILO source. One interval cannot cross surveys.
        sources=[d.source.reindex(key).to_numpy() for key in idx]
        same=np.ones(len(z),dtype=bool)
        for j in range(len(idx)):
            same &= (z.duration<=j%6) | (sources[j]==sources[0])
        z['source_'+str(period)]=np.where(same,sources[0],None)
    raw_fields=['direct_'+k for k in ['youth_u','adult_u','excess','youth_emp','unemployed_pop','no_job']]
    observed=['survey_'+s for s in fields]
    for col in raw_fields+observed+['adult_u','youth_excess','reported_u','youth_emp','youth_unemp_pop']:
        z[col+'_delta']=(z[col+'_1']-z[col+'_0'])/5
    same=z.source_0.eq(z.source_1) & z.source_0.notna()
    z['survey_consistent']=same
    return z


def estimates(x):
    out=[]
    for label,sub in [('all',x),('same_program',x[x.same]),('same_ilo',x[x.survey_consistent]),
                      ('same_both',x[x.survey_consistent&x.same]),('pre_covid',x[x.year1<=2019])]:
        for name,cols in [('direct',['direct_youth_u','direct_adult_u','direct_excess','direct_youth_emp',
                                      'direct_unemployed_pop','direct_no_job']),
                           ('ages',['survey_u_15_19','survey_u_20_24','survey_u_25_29','survey_u_15_24','survey_u_adult']),
                           ('reported',['reported_u']),('modeled',['adult_u','youth_excess','youth_emp','youth_unemp_pop'])]:
            required=[v+'_delta' for v in cols]
            q=sub.dropna(subset=required)
            if len(q)<50 or q.code.nunique()<12:continue
            for source in ['reported','modelled']:
                for col in cols+['signal']:
                    f=col+'_delta' if col!='signal' else col
                    rs=assess(q,name,[f],source=source)
                    for row in rs:
                        out.append(dict(scope=label,**row))
                if name=='ages':
                    terms=['survey_u_15_19_delta','survey_u_20_24_delta','survey_u_25_29_delta']
                    for r in assess(q,'ages_joint',terms,source=source):
                        out.append(dict(scope=label,**r))
                if name=='direct':
                    for r in assess(q,'joint',['direct_youth_u_delta','direct_adult_u_delta'],source=source):
                        out.append(dict(scope=label,**r))
    return pd.DataFrame(out)


def main():
    x=averages(prepare())
    results=estimates(x)
    results['holm']=np.nan
    test=results.query("source=='reported' and scope=='all' and spec in ['ages','direct','reported','modeled'] and term!='signal'").index
    results.loc[test,'holm']=adjust(results.loc[test].copy()).holm
    results.to_csv(root/'cohort_sources.csv',index=False,float_format='%.8g')
    print(results.query("source=='reported' and scope=='all'").round(3).to_string(index=False))
    print(results.query("source=='reported' and scope in ['same_ilo','same_both'] and spec=='ages' and term in ['survey_u_15_19_delta','survey_u_15_24_delta','signal']").round(3).to_string(index=False))
    print('2019 and earlier observations',x[x.year1<=2019].code.nunique())


if __name__=='__main__':
    main()
