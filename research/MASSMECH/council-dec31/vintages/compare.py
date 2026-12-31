"""From research/MASSMECH. Re-select gross pauses without conditioning on net attendance."""
from pathlib import Path
import pandas as pd
import numpy as np
from scipy.stats import t
out=Path(__file__).resolve().parent
src=out.parent
panel=pd.read_csv(src/'joint/panel.csv.gz').sort_values(['edition','stage','code','year'])
assert not panel.duplicated(['edition','stage','code','year']).any()
assert panel.groupby(['edition','stage','code']).year.diff().dropna().eq(1).all()
assert np.allclose(100*panel.roll/panel.age,panel.gross,equal_nan=True)
def windows(g):
    x=g.copy()
    a=g.groupby('code')
    for k in [-6,-3,0,3]:
        for col in ['age','roll','gross']:
            x[f'{col}{k}']=a[col].shift(-k)
    x['complete']=np.isfinite(x[['gross-6','gross-3','gross0','gross3']]).all(axis=1)
    x['stable']=True
    for k in range(-6,4):
        for col in ['entry','duration']:
            x['stable'] &= x[col]==a[col].shift(-k)
    x['support']=x.complete&x.stable
    x['prior']=x['gross-3']-x['gross-6']
    x['change']=x.gross0-x['gross-3']
    x['later']=x.gross3-x.gross0
    x['income0']=a.income.shift(3)
    x['growth']=100*np.log(x.roll3/x.roll0)
    x['age_growth']=100*np.log(x.age3/x.age0)
    x['positive']=100*(x.growth>0)
    x['restart']=100*(x.later>3)
    x['jump']=np.nan
    for k in [1,2,3]:
        x['jump']=np.fmax(x.jump,abs(np.log(a.roll.shift(-k)/a.roll.shift(1-k))))
    x['status']=np.select([~x.complete,~x.stable,x.prior<=3,x.change< -3,x.change<=3],['missing','structure','prior','decline','pause'],default='rise')
    x['selected']=x.status.isin(['pause','rise'])
    return x[x.year.between(2004,2019)].rename(columns={'year':'t'})
d=pd.concat([windows(g) for _,g in panel.groupby(['edition','stage'])],ignore_index=True)
d.to_csv(out/'windows.csv.gz',index=False,compression={'method':'gzip','mtime':0})
feb=d[d.edition=='feb']
old=pd.read_csv('did-dec31/pause_windows.csv').query("stage!='tertiary'")
ref=feb[feb.selected].merge(old,on=['code','t','stage'],how='outer',indicator=True,suffixes=('_n','_o'))
assert ref._merge.eq('both').all(),ref[ref._merge!='both'][['stage','code','t','_merge']].head()
assert (ref.status.eq('pause')==ref.treated).all()
assert np.allclose(ref.growth,ref.roll_o)
assert np.allclose(ref.later,ref.future)
print(d.groupby(['stage','edition','status']).size().unstack().to_string())
def meanweights(g):
    return 1/g.groupby('code').t.transform('size')/g.code.nunique()
def compare(g,method):
    g=g[g.selected].copy()
    if method=='did':g=g[g.income0.gt(0)]
    counts=g.groupby('t').status.nunique()
    g=g[g.t.isin(counts[counts==2].index)]
    p=g[g.status=='pause'].copy()
    c=g[g.status=='rise'].copy()
    p['weight']=meanweights(p)
    if method=='did':
        c['weight']=1/c.groupby('t').code.transform('size')
    else:
        c['weight']=meanweights(c)
    c['weight']*=c.t.map(p.groupby('t').weight.sum())/c.groupby('t').weight.transform('sum')
    assert np.isclose(p.weight.sum(),1) and np.isclose(c.weight.sum(),1)
    assert np.allclose(p.groupby('t').weight.sum(),c.groupby('t').weight.sum())
    row=dict(method=method,pauses=len(p),systems=p.code.nunique(),rises=len(c),controls=c.code.nunique(),years=p.t.nunique())
    for col in ['growth','positive','later','restart','age_growth','gross0','prior','change']:
        row[col]=np.dot(p.weight,p[col])
        row['control_'+col]=np.dot(c.weight,c[col])
        row['gap_'+col]=row[col]-row['control_'+col]
    return row
r=[]
for (stage,edition),g in d.groupby(['stage','edition']):
    for cut in [0,2006]:
        b=g[g.t.ge(2012)] if cut else g
        for method in ['rebound','did']:
            m=compare(b,method)
            if edition=='feb' and method=='rebound':
                old=pd.read_csv(src/'rebound'/f'{stage}-{cut}-observed.csv').query("sample=='main'").iloc[0]
                for key in ['positive','growth','later','restart','control_positive']:
                    assert np.isclose(m[key],old[key]),(stage,key,m[key],old[key])
            r.append(dict(stage=stage,edition=edition,cut=cut,**m))
q=pd.DataFrame(r)
q.to_csv(out/'estimates.csv',index=False)
print(q.query('cut==0')[['stage','edition','method','pauses','systems','rises','controls','positive','control_positive','growth','later']].round(2).to_string(index=False))
# Isolate changes in the observations from changes in selection.
n=d[d.edition=='nov']
joined=feb.merge(n,on=['code','t','stage'],validate='1:1',suffixes=('_f','_n'))
transitions=joined.groupby(['stage','status_f','status_n']).size().rename('windows').reset_index()
transitions.to_csv(out/'classification.csv',index=False)
def audit(g):
    first=g[g.edition=='feb'].copy()
    second=g[g.edition=='nov'].copy()
    cross=first.merge(second,on=['code','t','stage'],suffixes=('_f','_n'),validate='1:1')
    common=cross.support_f&cross.support_n
    selected=cross.selected_f&cross.selected_n&(cross.status_f==cross.status_n)
    pause=cross.status_f.eq('pause')&cross.status_n.eq('pause')
    rise=cross.status_f.eq('rise')&cross.status_n.eq('rise')
    raw=cross.complete_f&cross.complete_n
    outrows=[]
    for group,mask in [('both support',common),('same classification',selected),('fixed February',raw),('all',pd.Series(True,index=cross.index))]:
        z=cross.loc[mask,['code','t']]
        for data in [first,second]:
            x=data.merge(z,on=['code','t'],validate='1:1')
            if group=='fixed February':
                x['status']=cross.loc[mask,'status_f'].to_numpy()
                x['selected']=cross.loc[mask,'selected_f'].to_numpy()
            for method in ['rebound','did']:
                outrows.append(dict(group=group,stage=x.stage.iloc[0],edition=x.edition.iloc[0],**compare(x,method)))
    return outrows
decomp=pd.DataFrame([r for _,g in d.groupby('stage') for r in audit(g)])
decomp.to_csv(out/'decomposition.csv',index=False)
print(decomp.query("stage=='upper' and method=='rebound'")[['group','edition','pauses','systems','positive','control_positive','growth','later']].round(2).to_string(index=False))
u=joined.query("stage=='upper'").copy()
u['changed_status']=u.status_f.ne(u.status_n)
u['delta_growth']=u.growth_n-u.growth_f
u['delta_age']=u.age_growth_n-u.age_growth_f
u['delta_later']=u.later_n-u.later_f
u['sign_change']=u.positive_f.ne(u.positive_n)
u['change_count']=u.roll0_f.ne(u.roll0_n)|u.roll3_f.ne(u.roll3_n)
u['change_age']=u.age0_f.ne(u.age0_n)|u.age3_f.ne(u.age3_n)
u['rise_or_pause']=u.selected_f|u.selected_n
u[u.rise_or_pause].to_csv(out/'upper_changes.csv',index=False)
z=u.query("status_f=='pause' and status_n=='pause'")
print('common pause audit',len(z),z.code.nunique(),z[['change_count','change_age','sign_change']].sum().to_dict())
print('largest changes',z.nlargest(5,'delta_growth',keep='all')[['code','t','growth_f','growth_n']].round(2).to_string(index=False)[:300])
print(z.nsmallest(5,'delta_growth')[['code','t','growth_f','growth_n']].round(2).to_string(index=False))
results=[]
for (stage,edition),g in d.groupby(['stage','edition']):
    for group,x in [('all',g),('no jump',g[~(g.jump>np.log(1.25))]),('no extreme change',g[g.growth.abs()<=100*np.log(1.25)])]:
        m=compare(x,'rebound')
        results.append(dict(stage=stage,edition=edition,group=group,**m))
    for name in g[g.status=='pause'].code.unique():
        m=compare(g[g.code!=name],'rebound')
        results.append(dict(stage=stage,edition=edition,group='omit',code=name,**m))
pd.DataFrame(results).to_csv(out/'sensitivities.csv',index=False)
rows=[]
for label,section in [('all',d),('income',d[d.income0.gt(0)])]:
    for (stage,ed),g in section[section.selected].groupby(['stage','edition']):
        p=g[g.status=='pause'].copy()
        c=g[g.status=='rise'].copy()
        p['w']=meanweights(p)
        c['w']=meanweights(c)
        c['target']=c.t.map(p.groupby('t').w.sum())
        c['w_country']=c.w*c.target/c.groupby('t').w.transform('sum')
        c['w_year']=c.target/c.groupby('t').w.transform('size')
        c['delta']=(c.w_year-c.w_country)*c.positive
        rows.append(c[['code','t','stage','edition','w_country','w_year','positive','delta']].assign(sample=label))
pd.concat(rows).to_csv(out/'control_weights.csv',index=False)
