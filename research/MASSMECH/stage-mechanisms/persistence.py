"""Measured pay and spending windows only. An aggregate ratio is not a rate of return."""
from design import *
def episodes(x):
    g=x.groupby(['code','stage'])
    x['prepay']=g.W.shift(3)
    x['start']=x.year-3
    x['sustained']=True
    x['alllow']=True
    x['continuous']=True
    for j in [0,1,2,3]:
        w=g.W.shift(-j)
        x['continuous'] &= g.source.shift(-j).eq(x.source)&g.notes.shift(-j).eq(x.notes)&w.notna()
        x['sustained'] &= (w<=x.prepay-5)
        x['alllow'] &= (w<=100*np.log(1.10))
    x['sustained'] &= x.continuous
    x['alllow'] &= x.continuous
    q=x[x.dW.notna()&x.year.between(2002,2021)].copy()
    q['both']=np.minimum(q.nextG,q.nextB)
    q['net']=q.nextE.where(q.rise)
    q['flat_or_cut']=q.nextE.where(q.dG.lt(0))
    q['sustained']=q.sustained&q.paycut
    q['persistent_low']=q.alllow&q.paycut
    q['low_now']=q.W.le(100*np.log(1.10))&q.paycut
    q['now_G_up']=q.dG.gt(0)
    q['now_B_up']=q.dB.gt(0)
    save(q[['code','year','stage','region','source','prepay','W','dW','paycut','rise','continuous','sustained',
            'alllow','low_now','persistent_low','nextE','nextN','nextW','nextA','nextG','nextB','dE','dG','dB']],'pay_windows')
    samples={'compression':q.paycut,'other':~q.paycut,'same_time_support':q.paycut&q.continuous,
             'sustained':q.sustained,'low_now':q.low_now,'persistent_low':q.persistent_low,
             'stable':q.dW.abs()<5,'growing':q.dW>=5,'all_low':q.alllow}
    out=[];cases=[]
    for group,mask in samples.items():
        for stage in S:
            for label,k in [('ratio','nextE'),('count','nextN'),('continued','net'),('public','nextG'),('household','nextB'),('both','both')]:
                s=q[mask&q.stage.eq(stage)&q[k].notna()].sort_values(['code','year'])
                c=s.drop_duplicates('code').copy()
                c['value']=c[k]
                cases.append(c[['code','year','stage','prepay','W','value']].assign(group=group,outcome=label))
                means=s.assign(positive=s[k]>0).groupby('code').positive.mean()
                out.append(dict(group=group,stage=stage,outcome=label,windows=len(s),systems=len(c),up=int((c[k]>0).sum()),
                           down=int((c[k]<0).sum()),median=c[k].median() if len(c) else None,all_dates_country_share=means.mean()))
    save(pd.concat(cases),'first_pay_cases')
    save(pd.DataFrame(out),'pay_summary')
    print(pd.DataFrame(out).query("group in ['compression','sustained','persistent_low']").pivot(index=['stage','outcome'],columns='group',values=['systems','up']).to_string())
    # Conditional description of investment after compression versus a stable premium in the same system.
    dif=[]
    for stage in S:
        for outcome,k in [('ratio','nextE'),('continued','net'),('public','nextG'),('household','nextB')]:
            s=q[q.stage.eq(stage)&(q.paycut|(q.dW.abs()<5))&q[k].notna()].copy()
            s['up']=s[k]>0
            m=s.groupby(['code','paycut']).up.mean().unstack().reindex(columns=[False,True]).dropna()
            for code,v in m.iterrows():dif.append([stage,outcome,code,v[True],v[False],v[True]-v[False]])
    save(pd.DataFrame(dif,columns='stage outcome code compression stable difference'.split()),'within_system')
if __name__=='__main__':episodes(panel())
