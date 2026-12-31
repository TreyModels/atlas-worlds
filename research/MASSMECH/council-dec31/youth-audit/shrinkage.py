from models import *
x['older']=x['adult_u-3']-x.adult_u
x['total']=x['youth_u-3']-x.youth_u
x['net']=x.total-x.older
x['gdp_later']=x['gdp_log-3']-x.gdp_log
x['age_trend']=x.age_delta/5
x['own_count']=x.roll_delta/5
x['ratio_down']=x.growth.lt(0)
x['contract']=x.roll_delta.lt(0)
x['post_age']=x.future_age/5
x['pre_age']=x.age_delta/5
x['rate_delta']=x.youth_u-x.youth_u3
x['change']=x.own_count.clip(lower=0)
x['count_drop']=x.own_count.clip(upper=0)
x['count_flat']=x.own_count.abs()<=.2
x['country_both']=x.groupby('code').contract.transform('sum').ge(2) & x.groupby('code').growing.transform('sum').ge(2)
x['anchor']=x.year
m=x[x.country_both].copy()
for name,v in [('full',x),('both',m)]:
    for category,g in [('rising',v[v.growing.eq(1)]),('falling',v[v.contract])]:
        fit(name+'_'+category,g)
        fit(name+'_'+category+'_count',g,['own_count'])
        fit(name+'_'+category+'_net',g,outcome='net')
        fit(name+'_'+category+'_adult',g,outcome='older')
        fit(name+'_'+category+'_prior_control',g,controls=[*std,'previous_ue'])
        fit(name+'_'+category+'_same_window',g,outcome='previous_ue')
        fit(name+'_'+category+'_control_future_growth',g,controls=[*std,'gdp_later'])
fit('piecewise_count',x,['own_count','change'])
fit('piecewise_count_controls',x,['own_count','change'],[*std,'previous_ue'])
fit('piecewise_count_nonpandemic',x[x.year<=2016],['own_count','change'])
fit('piecewise_count_both',m,['own_count','change'])
fit('piecewise_count_same_support',m,['own_count','change'],[*std,'previous_ue'])
for label,group in [('falls',x[x.ratio_down]),('rises',x[x.rise.eq(1)])]:
    fit('ratio_'+label,group,['growth'])
    fit('ratio_'+label+'_basic_rates',group,controls=[*std,'previous_ue'])
    fit('ratio_'+label+'_net',group,outcome='net')
    fit('ratio_'+label+'_no_pandemic',group[group.year<=2016])
    fit('ratio_'+label+'_annual_nonoverlap',group[group.year.mod(3)==0])
for label,group in [('both_fall',x[x.ratio_down & x.contract]),('ratio_falls_count_grows',x[x.ratio_down & x.growing.eq(1)]),('both_rise',x[x.rise.eq(1) & x.growing.eq(1)]),('count_falls_ratio_rises',x[x.rise.eq(1) & x.contract])]:
    fit(label,group,['growth'])
    fit(label+'_prior_control',group,['growth'],[*std,'previous_ue'])
    fit(label+'_net',group,['growth'],outcome='net')
    fit(label+'_count',group,['own_count'])
    fit(label+'_without_outliers',group[group.growth.abs().lt(4)],['growth'])
    fit(label+'_count_without_outliers',group[group.own_count.abs().lt(4)],['own_count'])
for sign,group in [('up',x[x.growing.eq(1)]),('down',x[x.contract])]:
    for lag in [0,1]:
        total=group.dropna(subset=['youth_u-1','youth_u-4','upper_gross-1','upper_gross-4'])
        fit(sign+'_matching_dates_'+str(lag),total,outcome='delta' if lag==0 else 'youth_delta_disjoint')
        fit(sign+'_matching_dates_count_'+str(lag),total,['own_count'],outcome='delta' if lag==0 else 'youth_delta_disjoint')
    for q in [0,1]:
        v=group[group.year.mod(3).eq(q)]
        fit(sign+'_mod3_'+str(q),v)
    fit(sign+'_ex_nonpandemic',group[group.year.le(2016)])
    fit(sign+'_nonextreme',group[group.growth.abs().le(3)])
    fit(sign+'_within_count',group[group.own_count.abs().le(3)])
    fit(sign+'_no_change_cohort',group[group.age_delta.abs().lt(5)])
pd.DataFrame(out).to_csv(here/'shrinkage.csv',index=False,float_format='%.8g')
