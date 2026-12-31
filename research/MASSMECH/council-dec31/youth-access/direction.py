"""Compare the response of observed margins and bound the missing age-specific slope."""
import pandas as pd
import numpy as np
from pathlib import Path
from scipy.stats import t
import sys
root=Path(__file__).resolve().parent
sys.path.insert(0,str(root.parent/'youth-global'))
from timing import panel,fit,within,adjust
def run():
    data=pd.read_csv(root/'windows.csv')
    base=panel[['code','year','income_group','region','gdp_log','youth_u','adult_u','upper_completion','tertiary_gross']]
    data=data.merge(base,on=['code','year'],how='left')
    q=base[['code','year','gdp_log']].rename(columns={'gdp_log':'future_gdp'})
    data['last']=data.year+data.h
    data=data.merge(q.rename(columns={'year':'last'}),on=['code','last'],how='left')
    data['growth']=data.future_gdp-data.gdp_log
    output=[]
    for h in [3,5]:
        z=data[data.h.eq(h)]
        for name,v in [('all',z),('LMIC',z[z.income_group.ne('High income countries')]),
                       ('pre2020',z[z.last.lt(2020)]),('stable',z[(z.grad_share_change.abs()<=10)&(z.grad_worker_share_change.abs()<=10)]),
                       ('growing',z[z.grad_share_change.gt(0)])]:
            for signal in ['grad_share','grad_worker_share']:
                x=v.copy()
                x['predictor']=x[signal+'_change']/10
                for label in ['high_share','employment','high_intermediate_all','high_grad_all']:
                    x['response']=x[label+'_change']
                    controls=[signal+'_a',label+'_a','gdp_log','growth']
                    a=x.dropna(subset=controls+['predictor','response','region'])
                    a=a.groupby(['code','year'],as_index=False).first()
                    a=a[a.groupby('code').code.transform('size')>=2]
                    if a.empty:continue
                    r=fit(a,controls)
                    if r:output.append(dict(h=h,scope=name,signal=signal,outcome=label,**r))
                # Only controls observable at the start. No unknown age-specific occupational baseline.
                controls=[signal+'_a','gdp_log','growth','high_share_a','employment_a']
                a=x.dropna(subset=controls+['predictor','region'])
                a=a.groupby(['code','year'],as_index=False).first()
                a=a[a.groupby('code').code.transform('size')>=2]
                if a.code.nunique()<12:continue
                R,w,_=within(a,a[['predictor']+controls].to_numpy(float),'main')
                weights=np.linalg.pinv(R*np.sqrt(w[:,None]))[0]*np.sqrt(w)
                # The same survey year may be the end of one window and the start of another.
                # Combine its coefficients before selecting the feasible endpoints.
                start=a[['code','source','year','lo_a','hi_a','pop_lo_a','pop_hi_a']].copy()
                end=a[['code','source','last','lo_b','hi_b','pop_lo_b','pop_hi_b']].copy()
                start.columns=end.columns=['code','source','year','lo','hi','pop_lo','pop_hi']
                start['weight']=-weights
                end['weight']=weights
                b=pd.concat([start,end]).groupby(['code','year','source']).agg({'weight':'sum','lo':'first','hi':'first','pop_lo':'first','pop_hi':'first'})
                for prefix in ['','pop_']:
                    low=np.where(b.weight>=0,b[prefix+'lo'],b[prefix+'hi'])
                    high=np.where(b.weight>=0,b[prefix+'hi'],b[prefix+'lo'])
                    output.append(dict(h=h,scope=name,signal=signal,outcome=prefix+'bound',countries=a.code.nunique(),
                        windows=len(a),low=low@b.weight,high=high@b.weight))
    d=pd.DataFrame(output)
    for _,v in d.dropna(subset=['p']).groupby(['h','scope']):
        d.loc[v.index,'holm']=adjust(v.copy()).holm
    d.to_csv(root/'direction.csv',index=False,float_format='%.8g')
    print(d.query("scope=='all' and signal=='grad_share'").round(2).to_string(index=False))
if __name__=='__main__':run()
