"""Compare both directions of schooling and formal employment growth on identical country windows."""
import argparse
import hashlib
import json
from pathlib import Path
from zipfile import ZipFile

import numpy as np
import pandas as pd
from textbook_audit import estimate, extract

OUT=Path(__file__).resolve().parent
STAGES={'primary':'CR.MOD.1','lower':'CR.MOD.2','upper':'CR.MOD.3','tertiary':'GER.5T8'}


def read_counts(path):
    s=pd.read_csv(path,compression='gzip',low_memory=False)
    s=s[s.sex.eq('SEX_T')&s.classif1.eq('ECO_SECTOR_TOTAL')&s.source.str.startswith(('BA:','BB:'))&
        s.obs_status.isna()&s.obs_value.ge(0)]
    return s.rename(columns={'ref_area':'code','time':'year'}).set_index(['code','source','year']).obs_value


def build(raw,mirror):
    iloraw=raw/'relational-floor'
    published=OUT/'floor_normative_counts.csv'
    src=[iloraw/'formal-series.gz',raw/'global-goals-dec26/informal.csv.gz',published,iloraw/'working_age.zip',
         raw/'comparative-transitions-dec26/sdg202611.zip',mirror/'gdppc_log.json',mirror/'meta.json']
    n,rate=map(read_counts,src[:2])
    rebuilt=n*(100-rate)/rate.where(rate.between(1,100))
    official=pd.read_csv(published).set_index(['code','source','year']).formal
    counts=pd.concat([official.rename('published'),rebuilt.rename('reconstructed')],axis=1)
    counts=counts.where(counts>0)
    wide=counts.unstack(['year'])
    with ZipFile(src[3]) as z:
        pop=pd.read_csv(z.open(next(k for k in z.namelist() if k.startswith('API_'))),skiprows=4)
    pop=pop.set_index('Country Code').filter(regex=r'^\d{4}$').rename(columns=int)
    school=extract(src[4],'SDG_DATA_NATIONAL.csv',list(STAGES.values()))
    inc=pd.DataFrame(json.loads(src[5].read_text()),columns=['code','year','val']).pivot(index='code',columns='year',values='val')
    regions={k:v['region'].strip() for k,v in json.loads(src[6].read_text()).items() if v['region'].strip()!='Aggregates'}
    frames=[]
    for h in (3,5,10):
        for end in range(1995,2025-2*h):
            dates=[end,end+h,end+2*h]
            options=[]
            for order,key in enumerate(['published','reconstructed']):
                a=wide[key].reindex(columns=dates).dropna().set_axis(['jobs0','jobs1','jobs2'],axis=1)
                options.append(a.reset_index().assign(priority=order,method=key))
            g=pd.concat(options).sort_values(['priority','source']).drop_duplicates('code').set_index('code')
            if g.empty: continue
            g['region']=pd.Series(regions)
            g['income0']=np.log(inc[end].where(inc[end]>0))
            for i,year in enumerate(dates): g['pop'+str(i)]=pop[year]
            for stage,key in STAGES.items():
                q=g.copy()
                for i,year in enumerate(dates): q['school'+str(i)]=school[key].get(year,np.nan)
                frames.append(q.dropna().reset_index().assign(stage=stage,span=h,year=end+h))
    pd.concat(frames).drop(columns='priority').to_csv(OUT/'order_windows.csv.gz',index=False,float_format='%.12g',
                                                     compression={'method':'gzip','mtime':0})
    (OUT/'order_inputs.json').write_text(json.dumps({p.name:hashlib.sha256(p.read_bytes()).hexdigest() for p in src},indent=2)+'\n')


def analyze():
    data=pd.read_csv(OUT/'order_windows.csv.gz')
    rows=[]; coverage=[]
    for (h,stage),g in data.groupby(['span','stage']):
        for job_measure in ['headcount','per_working_age_resident']:
            q=g.copy()
            for i in range(3):
                v=q['jobs'+str(i)]
                if job_measure!='headcount': v=v*1000/q['pop'+str(i)]
                q['j'+str(i)]=np.log(v)
            q['early_jobs']=q.j1-q.j0; q['later_jobs']=q.j2-q.j1
            q['early_school']=q.school1-q.school0; q['later_school']=q.school2-q.school1
            for direction,exposure,outcome,prior in [('jobs_first','early_jobs','later_school','early_school'),
                                                      ('school_first','early_school','later_jobs','early_jobs')]:
                for spec in ['main','prior','pre2020','published_only']:
                    d=q.copy()
                    if spec=='pre2020': d=d[d.year+h<=2019]
                    if spec=='published_only': d=d[d.method.eq('published')]
                    d=d[d.groupby('code').code.transform('size')>=2]
                    c=['school0','j0','income0']
                    if spec=='prior': c.append(prior)
                    d=d.assign(x=d[exposure],y=d[outcome])
                    counts=dict(systems=d.code.nunique(),windows=len(d))
                    tags=dict(span=h,stage=stage,job_measure=job_measure,direction=direction,spec=spec)
                    for region,f in d.groupby('region'):
                        coverage.append(dict(**tags,region=region,systems=f.code.nunique(),windows=len(f),codes=' '.join(sorted(set(f.code)))))
                    r={}
                    if counts['systems']>=12 and counts['windows']>=40:
                        fit=estimate(d[['code','year','x','y',*c]],c,True)
                        r={k:fit[k] for k in ['estimate','correlation_low','correlation_high','p_slope_zero']}
                    rows.append(dict(**tags,**counts,**r))
                    if h==5 and spec=='main' and r:
                        for code in sorted(d.code.unique()):
                            z=d[d.code.ne(code)]
                            fit=estimate(z[['code','year','x','y',*c]],c,True)
                            rows.append(dict(**{**tags,'spec':'omit_'+code},systems=fit['systems'],windows=fit['windows'],estimate=fit['estimate']))
    out=pd.DataFrame(rows)
    # Main family contains four levels in two directions for the headcount measure.
    take=out.span.eq(5)&out.spec.eq('main')&out.job_measure.eq('headcount')
    p=out.loc[take,'p_slope_zero'].fillna(1).sort_values()
    out.loc[p.index,'holm_8']=(p*np.arange(len(p),0,-1)).cummax().clip(upper=1)
    out.to_csv(OUT/'order_estimates.csv',index=False,float_format='%.10g')
    pd.DataFrame(coverage).to_csv(OUT/'order_regions.csv',index=False)


if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--from-archive',action='store_true')
    p.add_argument('--raw',type=Path,default=Path.home()/'overnight-research-local')
    p.add_argument('--mirror',type=Path,default=Path.home()/'atlas-work-2026-11-23/lead_verify/mirror/data/data')
    args=p.parse_args()
    if not args.from_archive: build(args.raw,args.mirror)
    analyze()
