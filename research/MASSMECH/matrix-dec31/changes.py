from pathlib import Path
import pandas as pd,numpy as np
from scipy.stats import t
out=[]
cases=[]
def did(frame,study,stage,outcome,group='all',mode='year'):
    d=frame.dropna(subset=['pre','post','t','code','treated']).copy()
    d=d[np.isfinite(d['pre'])&np.isfinite(d['post'])]
    d['change']=d.post-d.pre
    keys=['t']+(['region'] if mode=='region' else [])
    if mode=='matched':
        d=d.dropna(subset=['base','income'])
        groups=[]
        for year,z in d.groupby('t'):
            a=z[z.treated]
            b=z[~z.treated]
            if b.empty or a.empty:continue
            scale=max(d.base.std(),.01)
            incomes=a.income.to_numpy()[:,None]-b.income.to_numpy()
            distances=((a.base.to_numpy()[:,None]-b.base.to_numpy())/scale)**2+incomes**2
            distances[np.abs(incomes)>=1]=np.inf
            nearest=np.argsort(distances,axis=1,kind='stable')[:,:3]
            i,j=np.nonzero(np.isfinite(np.take_along_axis(distances,nearest,axis=1)))
            contacts=a.code.astype(str)+'_'+str(year)
            controls=b.iloc[nearest[i,j]].copy()
            controls['key']=contacts.to_numpy()[i]
            exposed=a.iloc[np.unique(i)].copy()
            exposed['key']=contacts.to_numpy()[np.unique(i)]
            groups.extend([exposed,controls])
        if not groups:return
        d=pd.concat(groups)
        keys=['key']
    d=d[d.groupby(keys).treated.transform('nunique')==2].copy()
    if d.empty:return
    a=d[d.treated].copy()
    b=d[~d.treated].copy()
    a['w']=1/a.groupby('code').code.transform('size')/a.code.nunique()
    b['w']=b.groupby(keys).code.transform('size').rdiv(1)*b.set_index(keys).index.map(a.groupby(keys).w.sum())
    assert abs(b.w.sum()-1)<1e-6
    n=a.code.nunique()
    m=b.code.nunique()
    row=dict(study=study,stage=stage,outcome=outcome,group=group,mode=mode,treated=n,controls=m,events=len(a),comparison_periods=len(b))
    for key in ['pre','post','change']:
        v=np.dot(a.w,a[key])
        u=np.dot(b.w,b[key])
        row['treated_'+key]=v
        row['control_'+key]=u
        row[key+'_gap']=v-u
    delta=row['change_gap']
    assert np.isclose(delta,row['post_gap']-row['pre_gap'])
    # Country scores for a contrast of changes with fixed risk sets.
    agg=a.groupby(keys).apply(lambda z:np.average(z.change,weights=z.w),include_groups=False)
    ctrl=b.groupby(keys).change.mean()
    a['score']=a.w*(a.change-a.set_index(keys).index.map(ctrl)-delta)
    b['score']=-b.w*(b.change-b.set_index(keys).index.map(ctrl))
    z=pd.concat([a,b]).groupby('code').score.sum()
    se=np.sqrt((z**2).sum()*len(z)/(len(z)-1)) if len(z)>1 else np.nan
    if min(n,m)>=8:
        half=t.ppf(.975,min(n,m)-1)*se
        row.update(lo=delta-half,hi=delta+half,p=2*t.sf(abs(delta/se),min(n,m)-1) if se else np.nan)
    if mode=='year':
        a['control_change']=a.set_index(keys).index.map(ctrl)
        a['case_did']=a.change-a.control_change
        a['study']=study
        a['stage']=stage
        a['outcome']=outcome
        a['group']=group
        cases.append(a[['study','stage','outcome','group','code','t','w','pre','post','control_change','case_did']])
    out.append(row)
def finish(name):
    f=pd.DataFrame(out)
    for _,g in f.groupby(['study','group','mode']):
        p=g.p.dropna().sort_values()
        f.loc[p.index,'holm']=(p*np.arange(len(p),0,-1)).cummax().clip(upper=1)
    f.to_csv(name+'.csv',index=False)
    pd.concat(cases).to_csv(name+'_cases.csv.gz',index=False)
    print(name,len(f))
if __name__=='__main__':
    w=pd.read_csv('histories.csv')
    for col in ['roll','age','excess','staff','roll_up','aligned','same_year','residual_aligned','residual_same_year','survey','residual_survey']:
        for period in ['prior','middle']:
            for split in ['all','pop_direction','prior_direction']:
                groups=[('all',w)] if split=='all' else w.groupby(split)
                for label,g in groups:
                    z=g.assign(pre=g[period+'_'+col],post=g['post_'+col],base=g.baseline,income=g.log_income/100)
                    did(z,'pause_'+period,'upper',col,split+'_'+label)
                    if split=='all' and period=='prior':did(z,'pause_'+period,'upper',col,split+'_'+label,'region')
    finish('pause_did')
