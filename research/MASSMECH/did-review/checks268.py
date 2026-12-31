from run268 import *
from scipy.stats import false_discovery_control
from scipy.special import logit
from collections import Counter
v=pd.read_csv(out/'wealth_input.csv.gz')
x='comp_prim_1524'
y='comp_lowsec_1524'
for program in ['DHS','MICS','combined']:
    w=v if program=='combined' else v[v.program==program]
    h=w.pivot(index=['code','year','program'],columns='q',values=[x,y]).dropna()
    h.columns=[a+str(b) for a,b in h.columns]
    h=h.reset_index().sort_values(['code','year','program']).drop_duplicates(['code','year'])
    g=h.groupby('code')
    prior=g[x+'5'].shift(1)
    change=h[x+'5']-prior
    moved=(change>0).groupby(h.code).cummax().groupby(h.code).shift(1,fill_value=False)
    z=h[['code','year']].copy()
    z['year']=5*(z.year//5)
    z['arm']=flag((change>0)&~moved,(change<=0)&~moved)
    for j in range(1,6):
        k=y+str(j)
        z['pre']=(h[k]-g[k].shift(1))/(h.year-g.year.shift(1))
        z['post']=(g[k].shift(-1)-h[k])/(g.year.shift(-1)-h.year)
        test(156,program+' first observed Q5 rise → lower secondary Q'+str(j),z,'pp/year',kind='adjacent')
# Check that the same groups continue to move in the same direction after hiring.
f=pd.read_csv(out/'staffing.csv')
for st in stages:
    k=st+'_teachers'
    t0=arm(col(k),100*np.log(1.05))
    z=base_frame(t0)
    for y0 in ['pupils','teachers','pupils_per_teacher','age']:
        key=st+'_'+y0
        z[key+'_before']=col(key,before)
        z[key+'_during']=col(key)
        z[key+'_after']=col(key,after)
    z=z.dropna()
    for y0 in ['pupils','teachers','pupils_per_teacher','age']:
        key=st+'_'+y0
        z['pre']=z[key+'_during']
        z['post']=z[key+'_after']
        z['mid']=z[key+'_before']
        test(60,st+' common sample during to after → '+key,z,'log',kind='during to after')
    z['pre']=z[st+'_pupils_per_teacher_before']
    z['post']=z[st+'_pupils_per_teacher_during']+z[st+'_pupils_per_teacher_after']
    z['mid']=z[st+'_pupils_per_teacher_during']
    test(60,st+' cumulative pupils per teacher → '+st,z,'log',kind='six years vs prior',note='Post gap is six-year cumulative change, not annualized')
# Prior to a school expansion, compare age-specific stock and enrollment on the same histories.
for st in stages:
    z=base_frame(arm(col(st+'_gross'),3))
    z['pre']=col(st+'_age',before)
    z['post']=col(st+'_age',after)
    z['mid']=col(st+'_age')
    test(221,st+' gross rise → school-age population',z,'log',kind='demographic check')
# Independent reweighting and randomization checks on a fixed set of completed comparisons.
d=pd.read_csv(out/'cases.csv.gz')
d=d[(d.ID=='M060')&d.contrast.str.contains('primary_teachers rise.*primary_pupils$')&d.kind.eq('growth')].copy()
d['change']=d.post-d.pre
rng=np.random.default_rng(310126)
def estimates(q,arm0):
    z=q.assign(arm=arm0)
    z=z[z.groupby('year').arm.transform('nunique')==2]
    aa=z[z.arm==1]
    bb=z[z.arm==0]
    aw=1/aa.groupby('code').code.transform('size')/aa.code.nunique()
    ref=bb.groupby('year').change.mean()
    return float(np.dot(aw,aa.change-aa.year.map(ref)))
actual=estimates(d,d.arm)
loo=np.array([estimates(d[d.code!=k],d.arm) for k in d.code.unique()])
# Resample complete country influence vectors under a zero effect, keeping calendar weights fixed.
sc=d.groupby('code').score.sum().to_numpy()
draw=(rng.choice([-1,1],(9999,len(sc)))*sc).sum(1)
wild=(1+np.sum(abs(draw)>=abs(actual)))/10000
z=d.merge(p[['country','year','population']].rename(columns={'country':'code'}),on=['code','year'])
z=z.dropna(subset=['population'])
aa=z[z.arm==1].copy()
bb=z[z.arm==0].copy()
aw=np.exp(aa.population/100)/aa.groupby('code').code.transform('size')
aw=aw/aw.sum()
ref=bb.groupby('year').change.mean()
population=np.dot(aw,aa.change-aa.year.map(ref))
pd.DataFrame([dict(estimate=actual,loo_min=loo.min(),loo_max=loo.max(),wild_p=wild,draws=len(draw),population_weighted_exposed=population)]).to_csv(out/'sensitivity.csv',index=False)
# Reconstruct the two policy and household panels using the original same-country comparison.
for i,stage in [(101,'primary_secondary'),(102,'secondary_tertiary')]:
    q=pd.read_csv(D/'funding_reversals.csv').query('pair==@stage')
    if not q.empty:
        results.append(dict(ID='M%03d'%i,contrast=stage+' opposing cuts',sample='all',method='within country',kind='reversal',unit='log',treated=q.code.nunique(),controls=q.code.nunique(),events=len(q),comparisons=len(q),did=q.household_gap.mean(),note='Opposite cuts within same countries, four systems. No inference.'))
q=pd.read_csv(C/'law/results/comparisons.csv').query("check=='primary'").iloc[0]
results.append(dict(ID='M178',contrast='Nine years vs flanking mandates',sample='all',method='threshold comparison',kind='before after 2015',unit='pp',did=q.contrast_pp,note='Comparison of sustained mandate crossing rates across thresholds, no identified effect of recommendation'))
pd.DataFrame(results).to_csv(out/'checks.csv',index=False)
pd.DataFrame(audit).to_csv(out/'checks_support.csv',index=False)
print('checks',len(results),len(audit),actual,loo.min(),loo.max(),wild,population)
