"""Test the piecewise enrollment relationship on common survey support."""
from models import *
d=pd.read_csv(src/'observed.csv.gz')
d=d[d.young.notna()].set_index(['code','year','source']).sort_index()
sample=d.copy()
for offset in (-3,1,3,4):
    o=d.reset_index()
    o.year-=offset
    sample=sample.join(o.set_index(['code','year','source']).add_suffix(str(offset)))
z=x.merge(sample.reset_index(),on=['code','year'],how='inner')
z=z.dropna(subset=['young-3','young','young3']).drop_duplicates(['code','year'],keep=False)
z['y_obs']=z.young3-z.young
z['y_gap']=z.young4-z.young1
z['y_diff']=z.y_obs-z.delta
z['net_15_24']=z.y_obs-(z.adult3-z.adult)
z['count_growth']=z.roll_delta/5
z['expansion']=z.count_growth.clip(lower=0)
z['count_shrinks']=z.count_growth.lt(0)
z['count_grows']=z.count_growth.gt(0)
z['both_up']=z.count_grows & z.growth.gt(0)
z['both_down']=z.count_shrinks & z.growth.lt(0)
z['base_y']=z['young-3']
z['reported_change']=z['reported_u-3']-z.reported_u
sample_specs={'survey':z,'gapped':z.dropna(subset=['young4','young1','upper_gross-4','upper_gross-1'])}
for label,h in sample_specs.items():
    for case in ['all','count_grows','count_shrinks','both_up','both_down']:
        f=h if case=='all' else h[h[case]]
        if f.code.nunique()<20 or len(f)<80:continue
        for outcome in ['delta','y_obs','y_diff','net_15_24'] if label=='survey' else ['y_obs','y_gap','youth_delta_disjoint']:
            fit(label+'_'+case+'_'+outcome,f,outcome=outcome)
    for outcome in ['delta','y_obs','y_diff'] if label=='survey' else ['y_obs','y_gap']:
        fit(label+'_'+outcome+'_piecewise',h,['count_growth','expansion'],outcome=outcome)
pd.DataFrame(out).to_csv(here/'observed.csv',index=False,float_format='%.8g')
