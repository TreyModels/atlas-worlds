from rebuild import *
d=x.copy()
d['amplitude']=d.change.abs()
d['unemployment']=d.signal.abs()*5
d['extreme']=d.amplitude>10
d['survey_slope']=d.survey_signal
d['same_query']=d.same&d.survey_signal.notna()
d['switch_or_not']=d.program0+'|'+d.program1
d['large_change']=(d.change.abs()>10).astype(float)
d['adjusted']=d.change.clip(-10,10)
d['model_control']=d.model_change
d['large_cut']=d.change.clip(-8,8)
d['inequality']=d.initial*(100-d.initial)
d['relative']=d.change/d.gap
d['large_sample']=~d.extreme
for label,v in [('all',d),('same',d[d.same]),('unknown_or_switch',d[~d.same]),('LMIC',d[~d.income.eq('High income countries')]),('no_source',d[d.survey_signal.isna()]),('observed',d[d.survey_signal.notna()]),('observed_same',d[d.same_query])]:
    for threshold in [5,10,15,20]:
        subset=v[v.amplitude<=threshold]
        fit(label+'_drop_'+str(threshold),subset)
        fit(label+'_drop_FE_'+str(threshold),subset,effects=('year','code'))
        h=v.copy()
        h['trim']=h.change.clip(-threshold,threshold)
        fit(label+'_cap_'+str(threshold),h,outcome='trim')
        fit(label+'_cap_FE_'+str(threshold),h,outcome='trim',effects=('year','code'))
    fit(label+'_modelled',v,outcome='model_change')
    fit(label+'_base',v)
    fit(label+'_FE',v,effects=('year','code'))
    fit(label+'_same_initial_and_modelled',v,controls=[*factors,'model_initial'])
    fit(label+'_drop_extreme_predictors',v[v.unemployment<10])
    fit(label+'_drop_extreme_predictors_FE',v[v.unemployment<10],effects=('year','code'))
    fit(label+'_same_only_survey_year',v[v.gap.eq(3)],controls=[k for k in factors if k!='gap'])
    if label in ['all','same','LMIC']:
        for code in v.code.unique():
            fit(label+'_minus_'+code,v[v.code.ne(code)])
            fit(label+'_minus_FE_'+code,v[v.code.ne(code)],effects=('year','code'))
for label,v in [('all',d),('same',d[d.same]),('switch',d[d.switch])]:
    for col in ['survey_signal','reported_signal','signal']:
        w=v[v[col].notna()].copy()
        w['xvalue']=w[col].clip(-1.5,1.5)
        fit(label+'_'+col+'_trim_signal',w,signal='xvalue')
        fit(label+'_'+col+'_trim_signal_FE',w,signal='xvalue',effects=('year','code'))
out=pd.DataFrame(results)
out.to_csv(root/'influence.csv',index=False,float_format='%.9g')
print('Extreme outcomes',d.groupby(['same','switch','extreme']).size())
print('Large shifts by country',d[d.extreme].groupby('code').agg(n=('change','size'),max=('amplitude','max')).sort_values('max',ascending=False).head(20))
print('Influence range')
for label in ['all','same','LMIC']:
    for prefix in ['_minus_','_minus_FE_']:
        view=out[out.label.str.match(label+prefix+r'[A-Z]{3}$')]
        print(label,prefix,view.loc[[view.beta.idxmin(),view.beta.idxmax()],['label','beta','se','low','high']].to_string(index=False))
