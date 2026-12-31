"""School participation at the upper-secondary ages on different time alignments."""
from timing import panel, root, fit, adjust
import numpy as np
import pandas as pd


def data():
    diag=pd.read_csv(root.parent/'joint'/'panel.csv.gz')
    ready=diag[diag.stage.eq('upper')].copy()
    ready['net']=ready.net.where(ready.valid)
    ready['gross']=ready.gross.where(ready.gross.between(1,175))
    lab=panel[['code','year','youth_u','adult_u','youth_excess','youth_emp','gdp_log','income_group','region']]
    y=ready[['code','edition','year','net','gross','clean','age','entry','duration','roll']].merge(lab,on=['code','year'],how='inner')
    y['age_log']=100*np.log(y.age.where(y.age.gt(0)))
    y['roll_log']=100*np.log(y.roll.where(y.roll.gt(0)))
    return y


def windows(v,h):
    keys=['code','year']
    z=v.set_index(keys)[['region','income_group']]
    for lag in [-h,0,h,2*h]:
        m=v.drop(columns=['region','income_group']).copy()
        m.year-=lag
        z=z.join(m.set_index(keys).add_suffix(str(lag)))
    d=z.reset_index()
    for field in ['net','gross','youth_u','adult_u','youth_emp','youth_excess','gdp_log','age_log','roll_log']:
        for lab,a,b in [('pre',-h,0),('middle',0,h),('later',h,2*h)]:
            d[lab+'_'+field]=d[field+str(b)]-d[field+str(a)]
    d['valid_years']=d['entry0'].eq(d['entry'+str(h)]) & d['duration0'].eq(d['duration'+str(h)])
    d['clean']=d.clean0.eq(True)&d['clean'+str(h)].eq(True)
    return d


def run():
    y=data()
    results=[]
    for vintage,z in y.groupby('edition'):
        for h in [1,3]:
            a=windows(z,h)
            for field in ['net','gross','roll_log']:
                for signal in ['youth_u','youth_excess','youth_emp','adult_u']:
                    for scope,x in [('all',a),('same_calendar',a[a.valid_years]),('strict',a[a.clean]),
                                    ('LMIC',a[a.income_group.ne('High income countries')]),('no_covid',a[a.year+h<2020])]:
                        if field!='net' and scope!='all':continue
                        for timing in ['middle','pre','later']:
                            if signal!='youth_u' and timing!='middle':continue
                            d=x.copy()
                            d['response']=d['middle_'+field]
                            d['predictor']=d[timing+'_'+signal]/5
                            baseline=signal+str({'pre':-h,'middle':0,'later':h}[timing])
                            factors=[field+'0',baseline,'gdp_log0','middle_gdp_log','middle_age_log']
                            d=d.dropna(subset=['response','predictor','region']+factors)
                            d=d[d.groupby('code').code.transform('size')>=2]
                            r=fit(d,factors)
                            if r:results.append(dict(vintage=vintage,h=h,field=field,signal=signal,timing=timing,scope=scope,**r))
    d=pd.DataFrame(results)
    d['holm']=np.nan
    ids=d.query("vintage=='nov' and h==3 and scope=='all' and signal=='youth_u'").index
    d.loc[ids,'holm']=adjust(d.loc[ids].copy()).holm
    d.to_csv(root/'net_response.csv',index=False,float_format='%.8g')
    print(d.query("h==3 and signal=='youth_u' and (scope=='all' or (timing=='middle' and field=='net'))")[['vintage','field','scope','timing','countries','windows','estimate','low','high','holm']].round(3).to_string(index=False))


if __name__=='__main__':run()
