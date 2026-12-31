"""Same-source 15–19, 20–24 and 25–29 comparisons and age composition."""
from pathlib import Path
from timing import root, panel, fit, adjust
import numpy as np
import pandas as pd
import hashlib

raw=Path.home()/'overnight-research-local/massmech-ilo'
names={'u':'UNE_DEAP_SEX_AGE_RT_A','lf':'EAP_DWAP_SEX_AGE_RT_A','emp':'EMP_DWAP_SEX_AGE_RT_A',
       'population':'POP_XWAP_SEX_AGE_NB_A'}
bands={'AGE_5YRBANDS_Y15-19':'15_19','AGE_5YRBANDS_Y20-24':'20_24','AGE_5YRBANDS_Y25-29':'25_29',
       'AGE_YTHADULT_Y15-24':'15_24','AGE_YTHADULT_YGE25':'adult'}


def read():
    data=[]
    hashes=[]
    for field,series in names.items():
        path=raw/(series+'.csv.gz')
        hashes.append(hashlib.sha256(path.read_bytes()).hexdigest()+'  '+path.name)
        d=pd.read_csv(path,low_memory=False)
        d=d[d.sex.eq('SEX_T') & d.classif1.isin(bands) & d.obs_status.isna() & d.time.between(1991,2025)]
        d=d.rename(columns={'time':'year','ref_area':'code'})
        d=d[d.code.isin(panel.code) & d.obs_value.ge(0)]
        if field!='population':d=d[d.obs_value.le(100)]
        d['age']=d.classif1.map(bands)
        index=['code','year','source','age']
        d=d.drop_duplicates(index+['obs_value']).drop_duplicates(index,keep=False)
        d=d.pivot(index=index[:3],columns='age',values='obs_value').add_prefix(field+'_')
        data.append(d)
    x=pd.concat(data,axis=1).reset_index()
    x.to_csv(root/'age_series.csv.gz',index=False,compression={'method':'gzip','mtime':0})
    (root/'age_sources.sha256').write_text('\n'.join(hashes)+'\n')
    return x


def measures(x):
    df=x.copy()
    for key in ['15_19','20_24','25_29','15_24']:
        u,lf,emp=[df[f'{field}_{key}'] for field in ['u','lf','emp']]
        df['unemployed_'+key]=lf*u/100
        df['nonparticipation_'+key]=100-lf
        df['nojob_'+key]=100-emp
        df['identity_'+key]=(lf*(1-u/100)-emp).abs()
    for key in ['15_19','20_24']:
        df['active_'+key]=df['population_'+key]*df['lf_'+key]/100
    df['share_teen']=df.active_15_19/(df.active_15_19+df.active_20_24)
    df['weighted']=(df.u_15_19*df.share_teen+df.u_20_24*(1-df.share_teen))
    df['gap_youth']=df.u_15_24-df.u_adult
    return df


def prepare(x,gap):
    keys=['code','year','source']
    index=['code','year']
    d=panel[['code','year','income_group','region','upper_gross','upper_age_log','gdp_log','upper_logroll','youth_log']]
    columns=['upper_gross','upper_age_log','gdp_log','upper_logroll','youth_log']
    joined=x.merge(d,on=index)
    a=joined.set_index(keys)[['region','income_group']]
    for label,lag in [('base',-3),('now',0),('start',gap),('end',gap+3)]:
        z=joined.drop(columns=['region','income_group']).copy()
        z.year-=lag
        a=a.join(z.set_index(keys).add_suffix('_'+label))
    a=a.reset_index()
    for col in columns:
        a['d_'+col]=a[col+'_now']-a[col+'_base']
    a['predictor']=a.d_upper_gross/5
    a['teen_rate']=(a.u_15_19_end-a.u_15_19_start)*(a.share_teen_start+a.share_teen_end)/2
    a['older_rate']=(a.u_20_24_end-a.u_20_24_start)*(1-(a.share_teen_start+a.share_teen_end)/2)
    a['age_mix']=(a.share_teen_end-a.share_teen_start)*(
        (a.u_15_19_start+a.u_15_19_end-a.u_20_24_start-a.u_20_24_end)/2)
    a['combined']=a.weighted_end-a.weighted_start
    assert np.allclose(a.combined,a.teen_rate+a.older_rate+a.age_mix,equal_nan=True)
    return a


def estimate(a,fields,controls,school='all',common=False):
    d=a.copy()
    if school=='growing':
        d=d.loc[d.d_upper_logroll.gt(0)&d.d_upper_gross.gt(0)]
    if school=='contracting':
        d=d.loc[d.d_upper_logroll.le(0)]
    needed=['predictor','region','code','year','upper_gross_base','d_gdp_log','gdp_log_base','d_upper_age_log']+controls
    if common:
        needed+=fields
    result=[]
    for field in fields:
        g=d.dropna(subset=needed+[field]).copy()
        g=g.drop_duplicates(['code','year'],keep=False)
        g=g[g.groupby('code').code.transform('size')>=2].copy()
        g['response']=g[field]
        r=fit(g,['upper_gross_base','d_gdp_log','gdp_log_base','d_upper_age_log']+controls)
        if r is not None:result.append(dict(outcome=field,school=school,common=common,**r))
    return result


def run():
    f=root/'age_series.csv.gz'
    data=pd.read_csv(f) if f.exists() else read()
    x=measures(data)
    results=[]
    for gap in [0,1]:
        z=prepare(x,gap)
        for key in ['15_19','20_24','25_29','15_24','adult']:
            for measure in ['u','unemployed','nonparticipation','nojob']:
                if key=='adult' and measure!='u':continue
                col=measure+'_'+key
                z['change_'+col]=z[col+'_end']-z[col+'_start']
        for group in ['all','growing','contracting']:
            u=['change_u_'+key for key in ['15_19','20_24','25_29','15_24','adult']]
            for key in ['15_19','20_24','25_29','15_24','adult']:
                results.extend(dict(gap=gap,spec='separate',**r) for r in estimate(
                    z,['change_u_'+key],['u_'+key+'_base'],group))
            controls=['u_'+key+'_base' for key in ['15_19','20_24','25_29','15_24']]
            results.extend(dict(gap=gap,spec='same_ages',**r) for r in estimate(z,u[:4],controls,group,True))
            results.extend(dict(gap=gap,spec='components',**r) for r in estimate(
                z,['combined','teen_rate','older_rate','age_mix'],controls[:2],group,True))
            for key in ['15_19','20_24','25_29','15_24']:
                fields=['change_'+measure+'_'+key for measure in ['u','unemployed','nonparticipation','nojob']]
                zz=z[z['identity_'+key+'_start'].le(.1)&z['identity_'+key+'_end'].le(.1)]
                results.extend(dict(gap=gap,spec='same_labour',**r) for r in estimate(
                    zz,fields,['u_'+key+'_base','lf_'+key+'_base'],group,True))
    d=pd.DataFrame(results)
    d['holm']=np.nan
    idx=d.query("spec=='separate' and school=='all' and outcome!='change_u_adult'").index
    d.loc[idx,'holm']=adjust(d.loc[idx].copy()).holm
    d.to_csv(root/'age_results.csv',index=False,float_format='%.8g')
    print(d.query("spec in ['separate','components'] and school=='all'")[['gap','spec','outcome','countries','windows','estimate','low','high','holm']].round(3).to_string(index=False))


if __name__=='__main__':
    run()
