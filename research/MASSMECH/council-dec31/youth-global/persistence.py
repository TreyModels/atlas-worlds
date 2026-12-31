"""Observed expansion after a rise in unemployment, with and without enrolment pauses."""
from pathlib import Path
import pandas as pd
import numpy as np
from timing import windows, sample, grps, core
root=Path(__file__).resolve().parent


def summarise(z):
    w=1/z.groupby('code').code.transform('size')
    y=z.response
    return dict(countries=z.code.nunique(),windows=len(z),mean=np.average(y,weights=w),
                median=y.median(),pct_up=100*np.average(y.gt(0),weights=w),
                pct_up_two=100*np.average(y.ge(2),weights=w),pct_up_five=100*np.average(y.ge(5),weights=w),
                raw_pct_up=100*y.gt(0).mean(),raw_pct_up_two=100*y.ge(2).mean())


def run():
    rows=[]
    for source in [False,True]:
        for h,gap in [(3,0),(3,1),(5,0)]:
            x=windows(h,gap,source)
            for school in core:
                for group in ['all','LMIC','LIC']:
                    z,_=sample(x,school,'youth_u',group)
                    for prior,base in [('all',z),('paused',z[z['d_'+school].abs().le(1)]),
                                       ('expanding',z[z['d_'+school].gt(1)]),('falling',z[z['d_'+school].lt(-1)])]:
                        change=base.d_youth_u
                        for label,v in [('rose',change.gt(0)),('flat_or_fell',change.le(0)),
                                        ('rise_3pp',change.ge(3)),('fall_3pp',change.le(-3))]:
                            d=base[v]
                            if len(d)<5:continue
                            rows.append(dict(source='survey' if source else 'WDI',h=h,gap=gap,
                                             school=school,group=group,prior=prior,shock=label,**summarise(d)))
    p=pd.DataFrame(rows)
    p.to_csv(root/'persistence.csv',index=False,float_format='%.8g')
    print(p.query("source=='WDI' and group=='all' and h==3 and gap==0 and prior in ['all','paused']")[['school','prior','shock','countries','windows','mean','pct_up','pct_up_two','median']].round(2).to_string(index=False))


if __name__=='__main__':
    run()
