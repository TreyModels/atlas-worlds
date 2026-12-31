"""Do basic and tertiary labour markets predict different school decisions?"""
from pathlib import Path
import numpy as np
import pandas as pd
import hashlib
from scipy.stats import t
import sys
root=Path(__file__).resolve().parent
sys.path.insert(0,str(root.parent/'youth-global'))
from cohort_timing import prepare,fit
from timing import adjust
raw=Path.home()/'overnight-research-local'/'massmech-ilo'
codes={'AGE_YTHADULT_Y15-24':'15-24','AGE_YTHBANDS_Y20-24':'20-24',
       'AGE_YTHBANDS_Y25-29':'25-29','AGE_YTHADULT_YGE25':'25+'}
labels={'EDU_AGGREGATE_BAS':'basic','EDU_AGGREGATE_INT':'intermediate','EDU_AGGREGATE_ADV':'tertiary',
        'EDU_ISCED11_2':'lower','EDU_ISCED11_3':'upper','EDU_AGGREGATE_TOTAL':'total'}


def read():
    inputs=[]
    pieces=[]
    for field,prefix in [('unemployment','UNE_DEAP'),('employment','EMP_DWAP'),
                         ('unemployment','UNE_3EAP'),('employment','EMP_3WAP')]:
        fn=prefix+'_SEX_AGE_EDU_RT_A'
        p=raw/(fn+'.csv.gz')
        inputs.append(dict(name=fn,sha256=hashlib.sha256(p.read_bytes()).hexdigest(),url='https://rplumber.ilo.org/data/indicator/?id='+fn))
        d=pd.read_csv(p,low_memory=False)
        d=d[d.sex.eq('SEX_T')&d.classif1.isin(codes)&d.classif2.isin(labels)&d.obs_status.isna()
            &d.time.between(1991,2024)&d.ref_area.ne('USA')&d.obs_value.between(0,100)]
        d=d.rename(columns={'ref_area':'code','time':'year'})
        d['age']=d.classif1.map(codes)
        d['label']=d.classif2.map(labels)
        d['metric']=field
        pieces.append(d[['code','year','source','age','metric','label','obs_value']])
    z=pd.concat(pieces,ignore_index=True)
    idx=['code','year','source','age','metric','label']
    z=z.drop_duplicates(idx+['obs_value']).drop_duplicates(idx,keep=False)
    z=z.pivot(index=idx[:-1],columns='label',values='obs_value').reset_index()
    z.to_csv(root/'education.csv.gz',index=False,compression={'method':'gzip','mtime':0})
    pd.DataFrame(inputs).to_csv(root/'sources.csv',index=False)
    return z


def match(x,s):
    index=['code','year']
    s=s.drop_duplicates(index,keep=False).set_index(index)
    d=x.copy()
    for period in [0,1]:
        y=d.year if period==0 else d.year1
        dates=[pd.MultiIndex.from_arrays([d.code,y-k-j]) for k in [3,4,5] for j in range(6)]
        usable=[d.duration.to_numpy()>j%6 for j in range(len(dates))]
        first=s.source.reindex(dates[0]).to_numpy()
        keep=np.ones(len(d),dtype=bool)
        for j,date in enumerate(dates):
            keep &= ~usable[j]|(s.source.reindex(date).to_numpy()==first)
        d['source'+str(period)]=np.where(keep,first,None)
        for group in labels.values():
            val=np.zeros(len(d))
            for j,date in enumerate(dates):
                val+=np.where(usable[j],s[group].reindex(date).to_numpy(),0)
            d[group+'_'+str(period)]=val/(3*d.duration)
    d=d[d.source0.eq(d.source1)&d.source0.notna()].copy()
    for group in labels.values():
        d[group+'_change']=(d[group+'_1']-d[group+'_0'])/5
    d['basic_minus_tertiary']=d.basic_change-d.tertiary_change
    d['lower_minus_upper']=d.lower_change-d.upper_change
    d['excess']=d.basic_change-d.total_change
    d['baseline_difference']=d.basic_0-d.tertiary_0
    return d


def run(z,metric,age):
    controls=['base','gap','gdp_log_0','gdp_change','basic_0','intermediate_0','tertiary_0']
    required=['reported','basic_change','intermediate_change','tertiary_change']+controls
    a=z.dropna(subset=required).copy()
    out=[]
    for scope,x in [('all',a),('same_program',a[a.same]),('less_than_10',a[a.reported.abs().le(10)]),
                    ('pre_covid',a[a.year1<2020]),('fixed',a[a.groupby('code').code.transform('size')>=2])]:
        for group,terms in [('separate',['basic_change']),('separate',['intermediate_change']),
                            ('separate',['tertiary_change']),('difference',['basic_minus_tertiary']),
                            ('joint',['basic_change','tertiary_change']),
                            ('relative',['basic_minus_tertiary','tertiary_change']),
                            ('all_levels',['basic_change','intermediate_change','tertiary_change'])]:
            if x.code.nunique()<12 or len(x)<45:continue
            estimates=fit(x,terms,controls,fixed=scope=='fixed')
            for r in estimates:
                out.append(dict(age=age,metric=metric,scope=scope,spec=group,**r))
    b=z.dropna(subset=['lower_minus_upper','lower_0','upper_0','base','gap','gdp_log_0','gdp_change'])
    if len(b)>45 and b.code.nunique()>=12:
        for r in fit(b,['lower_minus_upper'],['base','gap','gdp_log_0','gdp_change','lower_0','upper_0']):
            out.append(dict(age=age,metric=metric,scope='all',spec='exact_levels',**r))
    return out


def main():
    x=prepare()
    path=root/'education.csv.gz'
    series=pd.read_csv(path) if path.exists() else read()
    rows=[]
    for (age,metric),s in series.groupby(['age','metric']):
        d=match(x,s)
        rows.extend(run(d,metric,age))
    a=pd.DataFrame(rows)
    a['holm']=np.nan
    ids=a.query("metric=='unemployment' and scope=='all' and spec=='difference'").index
    a.loc[ids,'holm']=adjust(a.loc[ids].copy()).holm
    a.to_csv(root/'results.csv',index=False,float_format='%.8g')
    print(a.query("scope=='all' and spec in ['separate','difference','exact_levels']").round(3).to_string(index=False))


if __name__=='__main__':
    main()
