"""Compare completion at two levels in the same country and survey interval."""
from cohort_timing import root, fit, prepare
from timing import panel
import pandas as pd
import numpy as np

a=pd.read_csv(root/'completion_exposure.csv')
meta=panel[['code','income_group']].drop_duplicates('code').set_index('code')
upper=a[a.stage=='upper'].set_index(['code','year','year1'])
lower=a[a.stage=='lower'].set_index(['code','year','year1'])
d=upper.join(lower,lsuffix='_upper',rsuffix='_lower',how='inner').reset_index().join(meta,on='code')
assert not d.duplicated(['code','year','year1']).any()
d['gap']=d.year1-d.year
d['change']=d.reported_upper-d.reported_lower
d['base_gap']=d.base_upper-d.base_lower
d['model_change']=d.modelled_upper-d.modelled_lower
d['base_gdp']=d.gdp_log_0_upper
d['delta_gdp']=d.gdp_log_1_upper-d.base_gdp
for k in ['youth_u','adult_u','reported_u','youth_excess','youth_emp']:
    d[k+'_change']=(d[k+'_1_upper']-d[k+'_0_upper'])/5
d['main']=d.youth_u_change
d['same']=d.same_upper&d.same_lower
d['same_both']=d.same&d.same_program_upper.eq(d.same_program_lower)
d['nonoverlap']=d.independent_upper&d.independent_lower
d['LMIC']=d.income_group.ne('High income countries')
d['start_difference']=d.base_gap
d['start_wealth']=d.base_gdp
d['labour_start']=d.youth_u_0_upper
d['same_before']=d.same_both&d.year1.lt(2020)


def run():
    rows=[]
    for name,q in [('all',d), ('same',d[d.same_both]), ('LMIC',d[d.LMIC]),
                   ('no_covid',d[d.year1<2020]),('same_before',d[d.same_before]),
                   ('nonoverlap',d[d.nonoverlap]),('exclude_large',d[d.reported_upper.abs().le(10)&d.reported_lower.abs().le(10)])]:
        factors=['base_upper','base_lower','gap','base_gdp','delta_gdp','labour_start']
        for sig in ['main','youth_excess_change','reported_u_change','adult_u_change']:
            z=q.dropna(subset=[sig]+factors).copy()
            if z.code.nunique()<15:continue
            for outcome in ['reported_upper','reported_lower','change','model_change']:
                for result in fit(z,[sig],factors,source=outcome):
                    rows.append(dict(scope=name,**result,measure=outcome))
    out=pd.DataFrame(rows)
    out.to_csv(root/'paired_levels.csv',index=False,float_format='%.8g')
    print(out.query("term=='main' and measure!='model_change'").round(3).to_string(index=False))
    print(out.query("scope=='same' and measure=='change'").round(3).to_string(index=False))


if __name__=='__main__':run()
