from audit import *
d=pd.read_csv(src/'observed.csv.gz')
index=['code','year','source']
obs=d.set_index(index).sort_index()
assert obs.index.is_unique
merged=d.copy()
for offset in (3,4,6,7):
    tab=d.copy()
    tab.year-=offset
    tab=tab.rename(columns={'young':'young'+str(offset),'adult':'adult'+str(offset)})
    merged=merged.merge(tab,on=index,how='left',validate='1:1')
p=primary.copy()
p['gross_count']=(p.roll3-p.roll)/p.age*20
p['age_change']=(p.participant_count3-p.participant_count)/p.age*20
q=p.merge(merged,on=['code','year'],how='inner')
for offset in [0,3,4,6,7]:
    c='young'+str(offset) if offset else 'young'
    q['rate_error'+str(offset)]=q[c]-q['youth_u'+str(offset) if offset else 'youth_u']
q['observed_later']=q.young6-q.young3
q['observed_gap']=q.young7-q.young4
q['observed_after']=q.observed_later/5
q['observed_after_gap']=q.observed_gap/5
q['observed_later_excess']=q.observed_later-(q.adult6-q.adult3)
q['observed_gap_excess']=q.observed_gap-(q.adult7-q.adult4)
q['observed_minus_model']=q.observed_later-q.later
q['observed_minus_model_gap']=q.observed_gap-q.gap
q['observed_adult']=q.adult6-q.adult3
q['observed_adult_gap']=q.adult7-q.adult4
q['rate_diff']=q.observed_later-q.later
q['rate_delta']=q.young3-q.young
q['reported_later']=q.reported_u6-q.reported_u3
q['reported_gap']=q.reported_u7-q.reported_u4
q['reported_after']=q.reported_later/5
s0=filter_data(q,['young','young3','young6']).drop_duplicates(['code','year'],keep=False)
s1=filter_data(q,['young','young3','young4','young6','young7','youth_u4','youth_u7']).drop_duplicates(['code','year'],keep=False)
s2=filter_data(q,['young3','young6']).drop_duplicates(['code','year'],keep=False)
s3=filter_data(q,['young4','young7','youth_u4','youth_u7']).drop_duplicates(['code','year'],keep=False)
p['reported_later']=p.reported_u6-p.reported_u3
p['reported_gap']=p.reported_u7-p.reported_u4
p['reported_after']=p.reported_later/5
national=filter_data(p,['reported_u','reported_u3','reported_u6'])
for tag,tab in [('same_source',s0),('same_source_gap',s1),('endpoint_only',s2),('gap_only',s3)]:
    for label,a in [('all',tab),('calendar',tab[tab.same]),('stable_calendar',tab[tab.all_years]),
                    ('clean',tab[tab.clean_pair]),('up',tab[tab.net_change>0]),('down',tab[tab.net_change<0]),
                    ('net_and_count_up',tab[tab.net_gain.gt(0)&tab.age_gain.gt(0)]),
                    ('net_and_gross_up',tab[tab.net_gain.gt(0)&tab.gross_gain.gt(0)]),
                    ('LMIC',tab[tab.income_group.ne('High income countries')]),('high',tab[tab.income_group.eq('High income countries')]),
                    ('no_covid',tab[tab.year<=2013]),('BA',tab[tab.source.str.startswith('BA:')])]:
        base=tag+'_'+label+'_'
        for term,l,r,t in [('later','young3','observed_later','later'),('gap','young4','observed_gap','gap')]:
            if tag=='gap_only' and term=='later':continue
            if tag!='gap_only' and tag!='same_source_gap' and term=='gap':continue
            basis=[control[0],l,*control[2:]]
            fit(base+term+'_model',a,response=t)
            fit(base+term+'_observed',a,response=r,controls=basis)
            fit(base+term+'_same_controls',a,response=r)
            fit(base+term+'_difference',a,response='observed_minus_model'+('_gap' if term=='gap' else ''))
            fit(base+term+'_observed_reverse',a,response='net_change',predictor='observed_after'+('_gap' if term=='gap' else ''),controls=basis)
            fit(base+term+'_age_excess',a,response=r+'_excess',controls=basis)
            fit(base+term+'_adult',a,response='observed_adult'+('_gap' if term=='gap' else ''),controls=basis)
            fit(base+term+'_age_count',a,response=r,predictor='age_gain',controls=['any_count',*basis[1:]])
            fit(base+term+'_gross',a,response=r,predictor='gross_gain',controls=['gross',*basis[1:]])
            fit(base+term+'_level',a,response=r,predictor='level_gain',controls=['level_count',*basis[1:]])
            if label not in ['up','down','net_and_count_up','net_and_gross_up']:fit(base+term+'_piecewise',a,response=r,predictor='net_rise',controls=[*basis,'net_gain'])
            if 'young' in a and tag in ['same_source','same_source_gap']:
                fit(base+term+'_observed_initial',a,response=r,controls=['net','young',*control[2:]])
                fit(base+term+'_model_initial',a,response=t,controls=start_control)
                fit(base+term+'_observed_joint',a,response=r,controls=[*basis,'rate_delta'])
for tag,tab in [('national',national),('national_gap',national.dropna(subset=['reported_gap'])),('national_calendar',national[national.same])]:
    for name,a in [('all',tab),('rises',tab[tab.net_change>0]),('falls',tab[tab.net_change<0]),('clean',tab[tab.clean_pair])]:
        for y in ['later','gap'] if tag=='national_gap' else ['later']:
            pref=tag+'_'+name+'_'+y
            fit(pref+'_model',a,response=y)
            fit(pref+'_reported',a,response='reported_'+y,controls=['net','reported_u3',*control[2:]])
            fit(pref+'_reported_common_ctrl',a,response='reported_'+y)
            fit(pref+'_reported_first',a,response='reported_'+y,controls=['net','reported_u',*control[2:]])
            fit(pref+'_reported_original',a,response='net_change',predictor='reported_after',controls=['net','reported_u3',*control[2:]])
print('Source coverage',s0.groupby('income_group').code.agg(['nunique','size']).to_string())
print('Survey sources',s0.source.str.split(':').str[0].value_counts().to_dict())
print('Missing observed',len(p)-len(s0))
absent=p.merge(s0[['code','year']].assign(has_source=True),on=['code','year'],how='left')
fit('no_source',absent[absent.has_source.isna()])
fit('no_source_initial',absent[absent.has_source.isna()],controls=start_control)
fit('no_source_reverse',absent[absent.has_source.isna()],response='net_change',predictor='after')
save('observed.csv')
