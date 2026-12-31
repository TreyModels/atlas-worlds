from rebuild import *
def add_rates(d,kind,periods):
    for j in periods:
        key=kind+str(j)
        d[key]=(d[key+'_1']-d[key+'_0'])/5
    return d
v=add_rates(x.copy(),'shift',range(-6,7))
v=add_rates(v,'lag',range(0,12))
for label,d,periods in [('all',v,range(-6,7)),('same',v[v.same],range(-6,7)),
                        ('cohort',v,range(-3,4)),('cohort_same',v[v.same],range(-3,4)),
                        ('nonswitch',v[v.identity],range(-3,4)),('prepandemic',v[v.end<2020],range(-3,4))]:
    h=d.dropna(subset=['shift'+str(j) for j in periods])
    for j in periods:
        k='shift'+str(j)
        fit(label+'_'+k,h,signal=k,controls=['initial','gap',k+'_0','gdp_log0','growth'])
        fit(label+'_'+k+'_shared_base',h,signal=k)
        fit(label+'_'+k+'_FE',h,signal=k,controls=['initial','gap',k+'_0','gdp_log0','growth'],effects=('code','year'))
        fit(label+'_'+k+'_model',h,signal=k,controls=['initial','gap',k+'_0','gdp_log0','growth'],outcome='model_change')
for label,d in [('lag',v),('lag_same',v[v.same]),('lag_nonswitch',v[v.identity])]:
    h=d.dropna(subset=['lag'+str(j) for j in range(12)])
    for j in range(12):
        k='lag'+str(j)
        fit(label+'_'+str(j),h,signal=k,controls=['initial','gap',k+'_0','gdp_log0','growth'])
        fit(label+'_'+str(j)+'_FE',h,signal=k,controls=['initial','gap',k+'_0','gdp_log0','growth'],effects=('year','code'))
for label,d in [('full',v),('same',v[v.same]),('never_switch',v[v.identity]),('disjoint',v[v.separated])]:
    for lo,hi in [(-3,3),(-6,6),(-4,4),(-2,2),(-1,1)]:
        other=['shift'+str(lo),'shift'+str(hi)]
        h=d.dropna(subset=other)
        fit(label+'_forward_and_backward_'+str(hi),h,controls=[*factors,*other])
        fit(label+'_forward_and_backward_FE_'+str(hi),h,controls=[*factors,*other],effects=('code','year'))
        fit(label+'_forward_and_backward_prior_lag_'+str(hi),h,controls=[*factors,*other,*[p+'_0' for p in other]])
        fit(label+'_forward_and_backward_altplus_'+str(hi),h,signal=other[1],controls=[*factors,'signal',other[0]])
        fit(label+'_forward_and_backward_altminus_'+str(hi),h,signal=other[0],controls=[*factors,'signal',other[1]])
for tag,d in [('all',v),('same',v[v.same]),('without_other',v[~v.program0.eq('other')&~v.program1.eq('other')])]:
    h=d.dropna(subset=['shift-4','shift4','lag0'])
    for period in ['lag0','shift4','shift-4','signal']:
        base=period+'_0' if period!='signal' else 'youth_u0'
        fit(tag+'_fixed_comparison_'+period,h,signal=period,controls=['initial','gap',base,'gdp_log0','growth'])
resultsfile('timing.csv')
