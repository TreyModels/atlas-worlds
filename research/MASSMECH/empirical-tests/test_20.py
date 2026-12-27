from lead_inputs import source, pd, sources, root, subprocess
import numpy as np
import sys
sys.path.insert(0, '..')
from recheck_x4 import read, COLUMNS
from io import StringIO

out = []
def record(lead, label, **values):
    out.extend((lead, label, key, value) for key,value in values.items())

a = pd.DataFrame(source(20,'disjoint')['cells'])
p = a.pivot(index=['predictor','fe','control'], columns=['mode','era'], values='beta')
for mode in ['level','change']:
    for label, rows in [('all',p[mode].dropna()),('common',p.dropna()[mode])]:
        neg = rows.lt(0).all(axis=1)
        record(20,mode+' '+label,n=len(rows),negative=neg.sum(),positive=rows.gt(0).all(axis=1).sum(),reverse=rows.prod(axis=1).lt(0).sum())
        if label=='all':
            for name in rows.index.unique('predictor'):
                subset = neg.drop(name,level='predictor')
                record(20,mode+' omit '+name,n=len(subset),negative=subset.sum(),majority=int(subset.mean()>.5))

a = source(21)
a = a[a.step.str.startswith(('A0 ','A1 '))]
p = a.pivot(index=['indicator','variant','n','countries'],columns='step',values='coef').dropna()
for variant,g in p.groupby('variant'):
    record(21,variant,n=len(g),negative=g.lt(0).all(axis=1).sum(),future_larger=(g.iloc[:,1].abs()>=g.iloc[:,0].abs()).sum())

for k,v in source(22,'care')['results'].items():
    if k.startswith('A3'):
        record(22,k,b=v['b'][2],abs_t=abs(v['t'][2]))
for k,v in source(22,'B_clean').items():
    if k.startswith('B1') and k!='B1_att_only':
        i=1 if k.endswith('only') else 2
        record(22,k,b=v['b'][i],abs_t=abs(v['t'][i]))

for k,v in source(23)['ews'].items():
    if k.endswith('slope'):
        record(23,k,b=v['mean'],mde=v['mde80'],ratio=abs(v['mean'])/v['mde80'])

a = pd.DataFrame(source(24))
for label,g in [('all',a),('first',a.sort_values('intro').drop_duplicates('iso'))]:
    runs=g[g.longest_run>=3]
    record(24,label,n=len(g),countries=g.iso.nunique(),runs=len(runs),run_countries=runs.iso.nunique(),maximum=g.max_post.max(),replacement=g.max_post.ge(2.1).sum())

a = pd.read_csv(StringIO(read('x4_input/x4_panel.csv'))).dropna(subset=list(COLUMNS)).sort_values('iso3')
arch = source(25)['results']['primary_S_order']
valid = a.iso3.isin([r['iso3'] for r in arch['validation']])
assert valid.sum()==21 and len(a)==61
exact = pd.concat([a[k+'_year_used'].eq(int(k[-4:])) for k in COLUMNS],axis=1).all(axis=1)
record(25,'dates',exact=exact.sum(),late=(a.out_2004_year_used>2004).sum())
for label,keep in [('all',a.iso3.notna()),('on time',a.out_2004_year_used<=2004),('exact',exact)]:
    train,test=keep&~valid,keep&valid
    y=a.out_2018-a.out_2004
    def standardized(x):
        return (x-x[train].mean())/x[train].std(ddof=0)
    score=standardized(2*a.edu_1998-a.edu_1991-a.edu_2004)-standardized(2*a.job_1998-a.job_1991-a.job_2004)
    design=np.column_stack([np.ones(len(a)),a.out_2004,score])
    def mae(x):
        fit=np.linalg.lstsq(x[train],y[train],rcond=None)[0]
        return abs(y[test]-x[test]@fit).mean()
    record(25,label,n=test.sum(),train=train.sum(),order=mae(design),baseline=mae(design[:,:2]),persistence=abs(y[test]).mean(),trend=abs(y[test]-y[train].mean()).mean())

a=source(26)
passed=a.verdict.eq('PASS')
positive=a.median_skill_persist.gt(0)
majority=a.share_cells_beating_persistence.gt(.5)
for label,g in [('all',a),('passed',a[passed])]:
    record(26,label,n=len(g),positive=positive[g.index].sum(),majority=majority[g.index].sum(),both=(positive&majority)[g.index].sum())

path=sources.loc[sources.lead.eq(26),'source'].iloc[0].split('/blob/')[1]
sha,name=path.replace('verdicts.csv','predictive.csv').split('/',1)
raw=subprocess.check_output(['git','show',sha+':'+name],cwd=root,text=True)
time=pd.read_csv(StringIO(raw)).query("split=='time'")
skill=time.skill_persist.dropna()
record(26,'time',n=len(skill),missing=len(time)-len(skill),median=skill.median(),positive=skill.gt(0).sum())

a=source(27).query("country=='KH' and sex=='all'")
for r in a.itertuples():
    record(27,str(r.wave)+' '+r.indicator,gap=r.survey_minus_unesco)
for label,g in [('all',a),('omit 2005',a[a.year!=2005])]:
    gap=g.survey_minus_unesco.abs()
    record(27,label,n=gap.count(),missing=gap.isna().sum(),median=gap.median(),maximum=gap.max())

a=source(28,'summary')
record(28,'draws',complete=a['draws_completed'],expected=a['draws_expected'])
for label,g in a['counts'].items():
    for variant,v in g.items():
        record(28,label+' '+variant,BH=v['BH_up'],BY=v['BY_up'])
pd.DataFrame(out,columns=['lead','label','measure','value']).to_csv('results-20.csv',index=False)
