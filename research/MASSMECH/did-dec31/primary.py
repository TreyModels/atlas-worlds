from did import *
p=pd.read_csv(R/'council-dec30/repeaters/primary.csv.gz')
p=p.merge(s.query("stage=='primary'")[['code','year','log_income','underlying','enrolment','log_age','log_roll','log_rate','clean']],on=['code','year'])
p=p.sort_values(['code','year'])
p['t']=p.year
p['repeat_share']=100*p.R/p['T']
p['repeat_rate']=100*p.R/p.A
p['other_rate']=100*(p['T']-p.R)/p.A
p['log_nonrepeat']=100*np.log((p['T']-p.R).where(p['T']>p.R))
p['log_repeat']=100*np.log(p.R.where(p.R>0))
p['rate']=100*p['T']/p.A
p['log_total']=100*np.log(p['T'].where(p['T']>0))
p['log_population']=100*np.log(p.A.where(p.A>0))
p['flags']=p[['T_m','T_q','R_m','R_q','A_m','A_q']].notna().any(axis=1)
p['u']=p.groupby('code').flags.transform(lambda v:v.rolling(7).sum().shift(-2).eq(0))
p['valid']=p.R.between(0,p['T'])&p['T'].gt(0)&p.A.gt(0)
p['coverage']=p.groupby('code').valid.transform(lambda v:v.rolling(7).sum().shift(-2).eq(7))
for mode in ['available','stable','unflagged']:
    eligible=p.coverage
    if mode!='available':eligible=eligible&p.underlying
    if mode=='unflagged':eligible=eligible&p.u
    for y in ['rate','repeat_rate','other_rate','repeat_share','log_nonrepeat','log_repeat','log_total','log_population']:
        z=window(p,y)
        z=z[eligible].merge(x,left_on=['code','t'],right_on=['code','year'])
        z=z[(z.COMP_delta>0)|(z.policy=='stable')].copy()
        z['treated']=z.COMP_delta>0
        run(z,'compulsory','primary',y,mode,variants=('calendar',))
f=pd.DataFrame(results)
f.to_csv('primary.csv',index=False)
print(f[['outcome','detail','treated','effect','placebo','effect_lo','effect_hi']].round(2).to_string(index=False))
