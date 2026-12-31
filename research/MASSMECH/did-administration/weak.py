from timing import *
from scipy.stats import t as student
out=Path('administration')
f=series('upper_completion',3)
f=f[f['class'].eq('Lower middle income countries')].copy()
f=f.dropna(subset=['upper_completion_lead','upper_completion_prior','upper_completion_during','upper_completion_after'])
f['arm']=np.select([f['shift']&f.count_shift,~f['shift']],[3,2],np.nan)
f=f.dropna(subset=['arm'])
u=match(f,(3,2))
assert len(u)==214
def run(z,name):
    m=dict(stage='upper_completion',horizon=3,sample='lower_middle',design='weak_signal',variant=name,arms='32')
    return analyze(z,(3,2),m,['upper_completion'])
rows=[]
rows+=run(u,'baseline')
for method in ['trend','labour']:
    rows+=run(match(f,(3,2),adjust=method),method)
for title,kwargs in [('same region',dict(region=True)),('no reused controls',dict(reuse=False)),('tighter match',dict(cal=(25,5))),('wider match',dict(cal=(60,15)))]:
    rows+=run(match(f,(3,2),**kwargs),title)
for label,z in [('2004–2009',f[f.year<=2009]),('2010–2018',f[f.year>2009])]:
    rows+=run(match(z,(3,2)),label)
for k in range(3):rows+=run(match(f[f.year%3==k],(3,2)),f'nonoverlapping {k}')
for code in u.code.unique():rows+=run(match(f[f.code!=code],(3,2)),f'omit {code}')
for region in u.region.dropna().unique():rows+=run(match(f[f.region!=region],(3,2)),f'omit region {region}')
for k,t in [('completion below 50',f.school<50),('completion 50 or higher',f.school>=50),('GDP growth',f.income_change>0),('GDP flat or declining',f.income_change<=0)]:
    rows+=run(match(f[t],(3,2)),k)
r=pd.DataFrame(rows)
r.to_csv(out/'signal.csv',index=False)
print(r[~r.variant.str.startswith('omit')][['variant','sets','min_country','prior','after','change','change_lo','change_hi','earlier']].round(3).to_string(index=False))
print('omit country range',r[r.variant.str.match('omit [A-Z]{3}$')].change.agg(['min','max']))
print('omit region range',r[r.variant.str.startswith('omit region')].change.agg(['min','max']))
# Distinguish the change in a pre-existing gap from absolute growth after the national shift.
for key in ['upper_completion_lead','upper_completion_prior','upper_completion_during','upper_completion_after','school','income','farm0','wage0','income_pre','education_pre']:
    print(key,(u[key]*u.wt).groupby(u.arm).sum().round(3).to_dict())
# Direct survey observations are checked independently of modelled annual completion.
d=p.set_index(['code','year'])
for y in ['upper_survey','upper_gross','upper_pupils','upper_teachers','lower_completion']:
    q=u.copy()
    for j,v in enumerate(['prior','during','after'],start=-1):
        arr=[d[y].reindex(pd.MultiIndex.from_arrays([q.code,q.year+3*r])).to_numpy() for r in [j,j+1]]
        q[y+'_'+v]=arr[1]-arr[0]
    q[y+'_lead']=np.nan
    result=analyze(q,(3,2),dict(stage='upper_completion',horizon=3,sample='lower_middle',design='direct',variant='same set',arms='32'),[y])
    if result:print(y,result[0]['sets'],result[0]['min_country'],round(result[0]['change'],2))
u[['code','year','arm','set','wt','income','school','f','w','fc','wc','upper_completion_lead','upper_completion_prior','upper_completion_during','upper_completion_after']].to_csv(out/'signal_cases.csv',index=False)
