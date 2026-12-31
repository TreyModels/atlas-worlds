from did import *
from scipy.stats import ttest_1samp
def finances():
    d=pd.read_csv(R/'council-dec30/different_cuts/opposite.csv')
    d=d[(d.declining=='g')&(d.basis=='oecd')].copy()
    d['first']=d.pair.str.split('_').str[0]
    d['sign']=np.where(d.cut==d['first'],1,-1)
    d['household_gap']=d.gap_pp*d.sign
    d['public_gap']=(d.payer_pct_cut-d.payer_pct_other)*d.sign
    d['household_relative']=100*np.log((100+d.other_pct_cut)/(100+d.other_pct_other))*d.sign
    d['public_relative']=100*np.log((100+d.payer_pct_cut)/(100+d.payer_pct_other))*d.sign
    out=[]
    for (pair,code),g in d.groupby(['pair','code']):
        v=g.groupby('sign')[['household_gap','public_gap','household_relative','public_relative']].mean()
        if len(v)!=2:continue
        change=v.loc[1]-v.loc[-1]
        out.append(dict(pair=pair,code=code,cut_first=(g.sign==1).sum(),cut_second=(g.sign==-1).sum(),**change.to_dict()))
    a=pd.DataFrame(out)
    a.to_csv('funding_reversals.csv',index=False)
    print(a.round(2).to_string(index=False))
    # Stage changes at the same time, matched by country and year.
    g=pd.read_csv(R/'spending-offsets/accounts/balanced_dates.csv')
    g=g.query("source=='oecd' and strict_three and unflagged and pair").copy()
    g['household_log']=100*np.log(g.h1/g.h0)
    g['government_log']=100*np.log(g.g1/g.g0)
    a=g.pivot(index=['code','start','end'],columns='stage',values=['household_log','government_log'])
    contrasts=[]
    for j,k in itertools.combinations(['primary','secondary','tertiary'],2):
        x=a['government_log'][j]-a['government_log'][k]
        y=a['household_log'][j]-a['household_log'][k]
        q=pd.DataFrame(dict(public=x,household=y)).dropna().reset_index()
        q['pair']=j+'_'+k
        contrasts.append(q)
    a=pd.concat(contrasts)
    a.to_csv('funding_gaps.csv',index=False)
    print(a.groupby('pair').agg(n=('code','size'),countries=('code','nunique')))
def aid():
    a=pd.read_csv(R/'council-dec30/primary_aid/national.csv')
    a['treated']=a.aid1>a.aid0
    a['shift']=np.log(a.aid1/a.aid0)
    a=a.merge(s.query("stage=='primary'")[['code','t','region','log_income']],on=['code','t'])
    for outcome in ['staff','pupils','population','staff_density','pupil_density','pupils_per_teacher']:
        z=a.copy()
        for period in ['before','after']:
            for i in [0,1]:
                k=period+str(i)
                if outcome in ['staff','population','pupils']:v=z[outcome+'_'+k]
                elif outcome=='pupils_per_teacher':v=z['pupils_'+k]/z['staff_'+k]
                else:v=z[outcome.split('_')[0].replace('pupil','pupils')+'_'+k]/z['population_'+k]
                z[k]=100*np.log(v)
            z[period]=z[period+'1']-z[period+'0']
        z['baseline']=z.before1
        for name,q in [('all',z),('large',z[z['shift'].abs()>=np.log(1.5)])]:
            run(q,'aid_rise_vs_fall','primary',outcome,name)
def schools():
    for stage,d in s.groupby('stage'):
        d=d.sort_values(['code','year']).copy()
        for exposure in ['pause','population','staffing','electricity','spending','fertility','enrolment','private']:
            if exposure=='pause':
                eligible=d.change.notna()&d.change.ge(-3)
                treatment=d.flat
            elif exposure=='population':
                v=d.groupby('code').log_age.diff(3)
                eligible=v.notna()
                treatment=v>0
            elif exposure=='staffing':
                v=d.groupby('code').log_density.diff(3)
                eligible=v.notna()
                treatment=v>0
            elif exposure=='electricity':
                v=d.groupby('code').electricity.diff(3)
                eligible=v.notna()&d.groupby('code').electricity.shift(3).lt(90)
                treatment=v>=5
            elif exposure=='spending':
                v=d.groupby('code').percapita.diff(3)
                eligible=v.notna()&d.spend_flag.isna()&d.groupby('code').spend_flag.shift(3).isna()
                treatment=v>=5
            elif exposure=='fertility':
                v=d.groupby('code').fertility.diff(3)
                eligible=v.notna()
                treatment=v<-.3
            elif exposure=='enrolment':
                eligible=d.change.notna()
                treatment=d.change>3
            else:
                v=d.groupby('code').private_share.diff(3)
                eligible=v.notna()
                treatment=v>0
            # Exposure ends at t. Later changes begin at t; earlier changes end at t−3.
            for outcome in ['enrolment','log_roll','log_age','log_staff','log_density','log_pupil_teacher','private_share','percapita','modelled','aligned','fertility','electricity','wage_emp']:
                y=d.groupby('code')[outcome]
                z=d[['code','t','region','log_income']].copy()
                z['baseline']=y.shift(3)
                z['before']=z.baseline-y.shift(6)
                z['after']=y.shift(-3)-d[outcome]
                z['log_income']=d.groupby('code').log_income.shift(3)
                z['treated']=treatment
                z=z[eligible&d.underlying&d.year.le(2019)]
                if outcome in ['log_staff','log_density','log_pupil_teacher']:z=z.loc[~d.loc[z.index,"staff_bad"]]
                if outcome in ['enrolment','log_roll','log_age']:z=z.loc[d.loc[z.index,"clean"]==1]
                run(z,exposure,stage,outcome,'nonoverlap',variants=('calendar',))
def exposure():
    for stage in ['primary','lower','upper']:
        d=s[s.stage==stage].sort_values(['code','year'])
        for policy in ['COMP','FREE']:
            for outcome in ['enrolment','log_roll','log_age','log_density','modelled','aligned']:
                z=window(d,outcome)
                z['start']=d.groupby('code').grade_start.shift(1)
                z['end']=d.groupby('code').grade_end.shift(1)
                z=z[d.underlying].merge(x,left_on=['code','t'],right_on=['code','year'])
                q=z[(z[policy+'_old']>=z.start)&(z[policy+'_old']<z.end)&(z[policy+'_delta']>=0)].copy()
                q['treated']=q[policy+'_delta']>0
                q=q[q.treated|q.policy.eq('stable')]
                run(q,policy+'_at_margin',stage,outcome,'within_stage',variants=('calendar','matched'))
if __name__=='__main__':
    finances()
    aid()
    exposure()
    schools()
    f=pd.DataFrame(results)
    for _,g in f.groupby(['study','detail','variant']):
        p=g.effect_p.dropna().sort_values()
        f.loc[p.index,'holm']=(p*np.arange(len(p),0,-1)).cummax().clip(upper=1)
    f.to_csv('extensions.csv',index=False)
    pd.concat(pairs).to_csv('extra_pairs.csv.gz',index=False,compression='gzip')
