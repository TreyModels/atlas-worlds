import pandas as pd
import numpy as np
import hashlib
import classify as c

d = pd.read_pickle('../coded.pkl')
d['usable'] = ~d.invalid & ~d.floor.isin(['empty','conflict'])
d['main'] = d.usable & d.site.ne('external_signal')
d['known'] = ~d.floor.isin(['unclear','preference_only','unmentioned','experience_waiver','empty','conflict'])
d['degree'] = d.floor.eq('degree')
d['narrow_degree'] = d.degree & d.explicit_degree
d['level'] = d.floor.eq('college_level')
d['college'] = d.degree | d.level
d['high'] = d.floor.eq('generic_complete')
d['shs'] = d.floor.eq('senior_complete')
d['trade_floor'] = d.floor.isin(['trade','trade_or_senior'])
d['shs_mention'] = d.senior
d['uncertain'] = d.floor.isin(['unclear','preference_only','unmentioned','experience_waiver'])
d['degree_mention'] = d.route_set.str.contains('degree')
d['college_mention'] = d.route_set.str.contains('college_level|degree')
d['cell_exp'] = d.cell+'|'+d.exp_signal.astype(str)
d['firm_id'] = d.firm.map(lambda s:hashlib.sha256(s.encode()).hexdigest()[:12])
d['job_id'] = d.cell.map(lambda s:hashlib.sha256(s.encode()).hexdigest()[:12])
d['title_id'] = d.title.map(lambda s:hashlib.sha256(s.encode()).hexdigest()[:12])
outcomes = ['college','degree','narrow_degree','level','high','shs','trade_floor','known','exp_signal','shs_mention','degree_mention','college_mention']
flags = ['literal_grade','senior','junior','generic','k12','trade','preference','alternative','waiver','experience','exp_optional']
main = d[d.main].copy()
def save(data,name):
    data.to_csv(name+'.csv',index=False,float_format='%.6f')

def tables():
    posts = pd.read_csv('posts.csv')
    posts['year'] = posts.date.str[:4].astype(int)
    years = posts.groupby('year').agg(posts=('url','size'),posts_with_titles=('rows',lambda x:x.gt(0).sum()),raw_titles=('rows','sum'))
    cov = d.groupby('year').agg(unique_ads=('cell','size'),invalid=('invalid','sum'),empty=('floor',lambda x:x.eq('empty').sum()),conflict=('conflict','sum'),with_text=('usable','sum'),in_sample=('main','sum'))
    cov['external'] = cov.with_text - cov.in_sample
    cov['local_signal'] = main[main.site.eq('local_signal')].groupby('year').size()
    cov['unmarked'] = cov.in_sample - cov.local_signal
    cov['classified'] = main[main.occupation.gt(0)].groupby('year').size()
    cov['firms'] = main.groupby('year').firm.nunique()
    cov['cells'] = main.groupby('year').cell.nunique()
    save(years.join(cov).reset_index(),'coverage')
    for subset, label in [(main,'main'),(d[d.usable],'bulletin')]:
        t = subset.groupby('year')[outcomes+flags].sum()
        t.insert(0,'n',subset.groupby('year').size())
        save(t.reset_index(),'annual_'+label)
        save(pd.crosstab(subset.year,subset.floor).reset_index(),'floors_'+label)
    by = main.groupby(['year','occupation'])
    t = by[outcomes].sum()
    t.insert(0,'n',by.size())
    t['label']=t.index.get_level_values('occupation').map(c.GROUPS)
    save(t.reset_index(),'occupations')
    titles = main.groupby(['title','occupation']).size().reset_index(name='ads')
    titles['group'] = titles.occupation.map(c.GROUPS)
    titles['title_id'] = titles.title.map(lambda s:hashlib.sha256(s.encode()).hexdigest()[:12])
    titles.loc[titles.title.str.contains(r'\d{4,}|(?:^| )\w+ (?:GMAIL|YAHOO|COM)\b')|titles.title.str.len().gt(80),'title']='[withheld]'
    save(titles,'crosswalk')
    save(main.groupby(['period','site','occupation','floor']).size().reset_index(name='ads'),'distribution')
    raw = main.loc[main.senior|main.junior|main.k12,['date','url','job_id','firm_id','title_id','site','occupation','floor','senior','junior','k12','generic','trade','preference','alternative']]
    save(raw,'cycle_references')
    save(main.groupby(['period','site'])[outcomes].sum().join(main.groupby(['period','site']).size().rename('n')).reset_index(),'location')
    save(main.groupby(['period','occupation'])[outcomes].sum().join(main.groupby(['period','occupation']).size().rename('n')).reset_index(),'groups')
    save(main.groupby(['period','firm_id','job_id','title_id','occupation','floor']).size().reset_index(name='ads'),'cells')

def compare(frame, name, key, weights='equal', post='post'):
    frame = frame[frame.period.isin(['pre',post])]
    if key == 'occupation':
        frame = frame[frame.occupation.gt(0)]
    grouped = frame.groupby([key,'period'])
    means = grouped[outcomes].mean().unstack().dropna()
    counts = grouped.size().unstack().loc[means.index]
    weight = counts.pre if weights=='baseline' else pd.Series(1,index=means.index)
    firms = frame[frame[key].isin(means.index)].firm.nunique()
    rows = []
    for outcome in outcomes:
        values = means[outcome]
        pre = np.average(values.pre,weights=weight)
        later = np.average(values[post],weights=weight)
        rows.append(dict(sample=name,comparison=post,unit=key,weights=weights,outcome=outcome,groups=len(means),firms=firms,
                         n_pre=int(counts.pre.sum()),n_later=int(counts[post].sum()),pre=pre,later=later,change=later-pre))
    return rows

def comparisons():
    rows = []
    baseline = main.assign(total='all')
    for label, frame in [('main',baseline),('full',d[d.usable].assign(total='all')),
                          ('known',baseline[baseline.known]),('unique_copy',baseline[~baseline.repeat]),
                          ('feb_dec',baseline[baseline.date.str[5:7]!='01']),
                          ('classified',baseline[baseline.occupation.gt(0)]),
                          ('no_exp_signal',baseline[~baseline.exp_signal]),
                          ('exp_signal',baseline[baseline.exp_signal]),
                          ('no_ambiguous_routes',baseline[baseline.known & ~baseline.alternative & ~baseline.preference]),
                          ('no_trade',baseline[baseline.known & ~baseline.trade_floor]),
                          ('no_large_firm',baseline[~baseline.firm.eq(baseline.firm.value_counts().index[0])]),
                          ('recent',baseline[(baseline.year>=2022)|(baseline.year==2015)]),
                          ('before_covid',baseline[baseline.year.isin([2015,2019])]),
                          ('endpoint',baseline[baseline.year.isin([2015,2025])])]:
        for key in ['total','occupation','firm','title','cell','cell_exp']:
            rows += compare(frame,label,key,'baseline' if key in ('total','occupation') else 'equal')
            if key in ('cell','firm','title'):
                rows += compare(frame,label,key,'baseline')
    rows += compare(baseline,'main','occupation','baseline','transition')
    rows += compare(baseline[baseline.site.eq('local_signal')],'local_signal','total','baseline')
    rows += compare(baseline,'main','cell','equal','transition')
    for year in range(2016,2026):
        single = baseline[baseline.year.isin([2015,year])].copy()
        single.loc[single.year==year,'period']=str(year)
        for key in ['total','occupation','cell']:
            rows += compare(single,'year',key,'equal' if key=='cell' else 'baseline',str(year))
    save(pd.DataFrame(rows),'comparisons')

def pairs():
    frame=main[main.period.isin(['pre','post'])]
    grouped=frame.groupby(['cell','period'])
    counts=grouped.size().unstack().dropna()
    rates=grouped[outcomes].mean().unstack().loc[counts.index]
    ids=frame.drop_duplicates('cell').set_index('cell').loc[counts.index,['firm_id','job_id','title_id','occupation']]
    result=ids.copy()
    result['pre_n']=counts.pre.astype(int)
    result['post_n']=counts.post.astype(int)
    for col in outcomes:
        for period in ['pre','post']:
            result[period+'_'+col]=rates[col][period]
    for period in ['pre','post']:
        result[period+'_floors']=grouped.floor.agg(lambda x:'|'.join(sorted(set(x)))).unstack().loc[counts.index,period]
    save(result.reset_index(drop=True),'matched')
    changes = []
    for sample, sub in [('all',result),('all_known',result[(result.pre_known==1)&(result.post_known==1)]),
                       ('stable_known',result[(result.pre_known==1)&(result.post_known==1)&~result.pre_floors.str.contains(r'\|')&~result.post_floors.str.contains(r'\|')]),
                       ('min_two',result[(result.pre_n>=2)&(result.post_n>=2)])]:
        for outcome in ['college','degree','narrow_degree','level','high','shs','trade_floor','exp_signal']:
            pre, post = sub['pre_'+outcome], sub['post_'+outcome]
            delta=post-pre
            loo = pd.DataFrame({'firm':sub.firm_id,'delta':delta}).groupby('firm').delta.agg(['sum','size'])
            loo=(delta.sum()-loo['sum'])/(len(delta)-loo['size'])
            changes.append(dict(sample=sample,outcome=outcome,pairs=len(sub),firms=sub.firm_id.nunique(),pre=pre.mean(),post=post.mean(),change=delta.mean(),up=(delta>0).sum(),down=(delta<0).sum(),equal=(delta==0).sum(),zero_to_all=((pre==0)&(post==1)).sum(),all_to_zero=((pre==1)&(post==0)).sum(),leave_one_low=loo.min(),leave_one_high=loo.max()))
    save(pd.DataFrame(changes),'paired_changes')
    cases=result[(result.pre_known==1)&(result.post_known==1)&((result.pre_degree!=result.post_degree)|(result.pre_college!=result.post_college))]
    links=frame[frame.cell.isin(cases.index)|frame.cell.isin(result[result.post_shs_mention.gt(0)].index)]
    save(links[['job_id','firm_id','title_id','date','url','period','floor','occupation','exp_signal','alternative','preference']],'case_links')

if __name__=='__main__':
    tables()
    comparisons()
    pairs()
