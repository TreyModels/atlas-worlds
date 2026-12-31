"""School-age participation and subsequent unemployment by student status."""
from pathlib import Path
import sys
import numpy as np
import pandas as pd

root=Path(__file__).resolve().parent
sys.path.insert(0,str(root.parent/'youth-global'))
from timing import fit,adjust
from participation import data,windows


def sample():
    z=data()
    z=windows(z[z.edition.eq('nov')],3)
    z=z[['code','year','region','net0','net3','gross0','gross3','age_log0','age_log3',
         'gdp_log0','gdp_log3','clean','valid_years','income_group','youth_u0','youth_u3','youth_u6']]
    z=z[z.net0.notna()&z.net3.notna()].copy()
    z['predictor']=(z.net3-z.net0)/5
    z['age_change']=z.age_log3-z.age_log0
    z['growth']=z.gdp_log3-z.gdp_log0
    s=pd.read_csv(root/'rates.csv.gz')
    columns=['code','source','year','age','u_NO','u_YES','u_TOTAL','student_lf_share',
             'student_share','without_work_NO','without_work_TOTAL','active_NO','active_TOTAL',
             'employed_NO','employed_TOTAL','rate_difference']
    s=s[columns]
    ix=['code','source','age','year']
    pieces=[]
    for lag in [0,3,4,6,7]:
        part=s.copy()
        part.year-=lag
        pieces.append(part.set_index(ix).add_suffix('_'+str(lag)))
    q=pd.concat(pieces,axis=1).reset_index()
    return z.merge(q,on=['code','year'],how='inner')


def main():
    d=sample()
    outcomes=['u_NO','u_YES','u_TOTAL','student_lf_share','student_share','without_work_NO','without_work_TOTAL',
              'active_NO','active_TOTAL','employed_NO','employed_TOTAL','rate_difference']
    rows=[]
    for age,g in d.groupby('age'):
        for gap in [0,1]:
            for label,initial in [('anchor',3),('initial',0)]:
                start=3+gap
                end=6+gap
                fields=['net0','age_change','growth','gdp_log0','u_TOTAL_'+str(initial),'region']
                cols=fields+['u_TOTAL_'+str(start),'u_TOTAL_'+str(end),'u_NO_'+str(start),'u_NO_'+str(end)]
                base=g.dropna(subset=cols).drop_duplicates(['code','year'],keep=False)
                for scope,s in [('all',base),('rising',base[base.predictor>0]),('calendar',base[base.valid_years])]:
                    x=s[s.groupby('code').code.transform('size').ge(2)].copy()
                    if x.code.nunique()<12:continue
                    for y in outcomes+['modelled']:
                        if y=='modelled':
                            if gap:continue
                            x['response']=x.youth_u6-x.youth_u3
                        else:
                            x['response']=x[y+'_'+str(end)]-x[y+'_'+str(start)]
                        res=fit(x.dropna(subset=['response']),fields[:-1])
                        if res:rows.append(dict(age=age,gap=gap,controls=label,scope=scope,outcome=y,**res))
    out=pd.DataFrame(rows)
    out['holm']=np.nan
    idx=out.query("scope=='all' and controls=='anchor' and outcome in ['u_NO','u_TOTAL','u_YES'] and age!='15-29'").index
    out.loc[idx,'holm']=adjust(out.loc[idx].copy()).holm
    out.to_csv(root/'after.csv',index=False,float_format='%.8g')
    print(out.query("age=='15-24' and scope=='all' and controls=='anchor'")[['gap','outcome','countries','windows','estimate','low','high','holm']].round(3).to_string(index=False))
    print(out.query("scope=='all' and controls=='anchor' and outcome=='u_NO'").round(3).to_string(index=False))


if __name__=='__main__':
    main()
