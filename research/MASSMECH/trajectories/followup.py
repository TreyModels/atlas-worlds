"""Selected diagnostic comparisons. See FOLLOWUP.md for prior exposure."""
from common import *
def run():
    x=basepanel()
    g=x.groupby(['code','stage'])
    y=x[['code','year','stage','ratio']].copy()
    y['change']=x.ratio-g.ratio.shift(3)
    y['number']=100*np.log(x.roll/g.roll.shift(3))
    y['pupil']=50*(x.roll-g.roll.shift(3))*(1/x.age+1/g.age.shift(3))
    y['age']=y.change-y.pupil
    stages=dict(zip(ST,['lower','primary','lower','upper']))
    y=y.set_index(['stage','year','code'])
    q=pd.read_csv(R/'pairs.csv')
    q=q[q.discordant & (q.left_outcome.eq('up')|q.right_outcome.eq('up'))].copy()
    order=q.left_outcome.eq('up')
    q['first']=np.where(order,q.left,q.right);q['other']=np.where(order,q.right,q.left)
    q['other_outcome']=np.where(order,q.right_outcome,q.left_outcome)
    q=q.reset_index(drop=True)
    z=pd.read_csv(R/'pairs_support.csv').set_index(['kind','stage','year','code'])
    for side in ['first','other']:
        x=z.loc[pd.MultiIndex.from_arrays([q.kind,q.stage,q.year,q[side]])]
        q[side+'_income_group']=x.income_group.values
        q[side+'_ratio_group']=x.ratio_group.values
        for key,years in [('prior',-1),('early',-4),('future',7),('target',3)]:
            a=y.reindex(pd.MultiIndex.from_arrays([q.stage if key=='target' else q.stage.map(stages),q.year+years,q[side]]))
            cols=['ratio','number','pupil','age','change'] if key=='prior' else (['number'] if key=='target' else ['change'])
            for k in cols:q[side+'_'+key+'_'+k]=a[k].values
    for k in ['prior_ratio','prior_number','prior_pupil','prior_age','prior_change','early_change','future_change','target_number']:
        q[k]=q['first_'+k]-q['other_'+k]
    def score(v):return (v>1.e-9).astype(float)+0.5*(v.abs()<=1.e-9).astype(float)
    q['hit']=score(q.prior_change).where(q.prior_change.notna())
    cols=['kind','stage','year','prior','distance','first','other','other_outcome']
    write(q[q.kind=='main'][cols+list(q.columns[q.columns.get_loc('other_outcome')+1:])],'adjacent_pairs')
    output=[];omitted=[]
    def save(t,lab):
        t=t[t.prior_change.notna()]
        if len(t)==0:return
        output.append(dict(stage=s,prior=c,sample=lab,pairs=len(t),systems=len(set(t['first'])|set(t['other'])),
            hits=t.hit.sum(),share=t.hit.mean(),tied=(t.hit==.5).sum(),ratio_gap=t.prior_change.mean(),pupil_contribution=t.prior_pupil.mean(),
            age_contribution=t.prior_age.mean(),adjacent_roll_hits=score(t.prior_number).sum(),target_roll_hits=score(t.target_number).sum(),
            earlier_n=t.early_change.notna().sum(),earlier_hits=score(t.early_change.dropna()).sum(),reverse_n=t.future_change.notna().sum(),
            reverse_hits=score(t.future_change.dropna()).sum()))
    for (s,c),sub in q.groupby(['stage','prior']):
        main=sub[(sub.kind=='main')&sub.prior_change.notna()]
        for k,u in sub.groupby('kind'):save(u,k)
        save(main[main.prior_ratio.abs()<=7.5],'adjacent_within7.5')
        save(main[main.abs_prior_gap<=3],'prior_within3')
        save(main[main.early_change.notna()],'early_common')
        save(main[main.future_change.notna()],'reverse_common')
        save(main[main.year<=2011],'earlier_origins')
        for income in ['low','middle','high']:
            save(main[main.first_income_group.eq(income)&main.other_income_group.eq(income)],income)
        for k in ['flat','down']:save(main[main.other_outcome==k],'vs_'+k)
        used=set();idx=[]
        for r in main.sort_values(['distance','year','left','right']).itertuples():
            if r.left not in used and r.right not in used:
                idx.append(r.Index);used.update([r.left,r.right])
        save(main.loc[idx],'unique')
        for code in sorted(set(main.left)|set(main.right)):
            v=main[(main.left!=code)&(main.right!=code)]
            omitted.append([s,c,code,len(v),v.hit.sum(),v.hit.mean()])
    write(pd.DataFrame(output),'adjacent_checks');write(pd.DataFrame(omitted,columns='stage prior omitted pairs hits share'.split()),'adjacent_omissions')
    a=pd.read_csv(R/'pairs_support.csv')
    a=a[a.kind.eq('main')&a.matched]
    tt=[]
    for col in ['ratio_group','income_group']:
        for (s,c,h),sub in a.groupby(['stage','prior',col]):
            tt.append(dict(stage=s,prior=c,group=col,band=h,systems=sub.code.nunique(),windows=len(sub),
                           **{k:(sub.outcome==k).sum() for k in CATS},share_up=sub.outcome.eq('up').mean()))
    write(pd.DataFrame(tt),'matched_start')
if __name__=='__main__':run()
