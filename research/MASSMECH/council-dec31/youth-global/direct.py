"""Compare the archived direct ILO series with WDI and the survey benchmark."""
from pathlib import Path
import pandas as pd
import numpy as np
import hashlib
import timing

root=Path(__file__).resolve().parent
raw=Path.home()/'overnight-research-local'/'massmech-ilo'


def read():
    values={}
    hashes=[]
    for col,series in [('u','UNE_2EAP_SEX_AGE_RT_A'),('emp','EMP_2WAP_SEX_AGE_RT_A'),
                        ('lfp','EAP_2WAP_SEX_AGE_RT_A')]:
        path=raw/(series+'.csv.gz')
        hashes.append(hashlib.sha256(path.read_bytes()).hexdigest()+'  '+path.name)
        data=pd.read_csv(path)
        d=data[data.sex.eq('SEX_T') & data.ref_area.isin(timing.panel.code)]
        d=d.rename(columns={'time':'year','ref_area':'code'})
        for k,age in [('youth','AGE_YTHADULT_Y15-24'),('adult','AGE_YTHADULT_YGE25')]:
            z=d[d.classif1.eq(age)].set_index(['code','year'])
            assert not z.index.duplicated().any()
            values[k+'_'+col]=z.obs_value
    tab=pd.DataFrame(values).reset_index()
    tab.to_csv(root/'direct.csv.gz',index=False,compression={'method':'gzip','mtime':0})
    (root/'direct_sources.sha256').write_text('\n'.join(hashes)+'\n')
    return tab


def split(z,school,direction,group):
    if group=='both_rise':
        return z[z.d_upper_gross.gt(0)&z.d_upper_logroll.gt(0)]
    if group=='roll_fall':
        return z[z.d_upper_logroll.lt(0)]
    return z


def run():
    data=read()
    extra=data.rename(columns={k:'ilo_'+k for k in data.columns if k not in ['code','year']})
    z=timing.panel.merge(extra,on=['code','year'],how='left')
    z['ilo_youth_unemp_pop']=z.ilo_youth_u*z.ilo_youth_lfp/100
    z['ilo_youth_no_job']=100-z.ilo_youth_emp
    z['ilo_youth_out']=100-z.ilo_youth_lfp
    z['ilo_youth_excess']=z.ilo_youth_u-z.ilo_adult_u
    rows=[]
    for gap in [0,1]:
        timing.windows.cache_clear()
        timing.panel=z.copy()
        original=timing.windows(3,gap,False)
        timing.panel=z.copy()
        for field in ['youth_u','youth_emp','youth_lfp','adult_u','youth_excess','youth_unemp_pop','youth_no_job','youth_out']:
            timing.panel[field]=z['ilo_'+field]
        timing.windows.cache_clear()
        archived=timing.windows(3,gap,False)
        for school in timing.core:
            for direction in ['forward','reverse']:
                for signal in ['youth_u','youth_excess','youth_no_job','youth_unemp_pop','youth_out']:
                    a,f=timing.sample(original,school,signal,direction=direction)
                    b,_=timing.sample(archived,school,signal,direction=direction)
                    keys=['code','year']
                    both=a[keys].merge(b[keys],on=keys,how='inner')
                    for subset in (['all','both_rise','roll_fall'] if school=='upper_gross' else ['all']):
                        for source,x in [('WDI',a),('direct',b)]:
                            case=split(x.merge(both,on=keys),school,direction,subset)
                            r=timing.fit(case,f)
                            if r is not None:
                                rows.append(dict(school=school,direction=direction,gap=gap,signal=signal,
                                                 source=source,subset=subset,**r))
    out=pd.DataFrame(rows)
    out.to_csv(root/'direct_checks.csv',index=False,float_format='%.8g')
    print(out.query("signal=='youth_u' and gap==0")[['school','direction','source','subset','countries','windows','estimate','low','high']].round(3).to_string(index=False))
    print(out.query("school=='upper_gross' and direction=='reverse' and subset=='all' and gap==0")[['signal','source','estimate','low','high']].round(3).to_string(index=False))


if __name__=='__main__':
    run()
