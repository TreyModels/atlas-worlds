import pandas as pd,numpy as np
p=pd.read_csv('population_windows.csv').query("calendar=='disjoint'")
for measure,g in p.groupby('measure'):
    print(measure)
    for name,s in [('all',g),('growth',g[g.pupils_late>0]),('gain',g[g.gain==1]),('gain_growth',g[(g.gain==1)&(g.pupils_late>0)])]:
        cols=['pupils_late','agecount_late','pipeline','residual']
        m=s.groupby('iso')[cols].mean().mean()
        print(name,len(s),s.iso.nunique(),m.round(2).tolist(),(100*m/m.iloc[0]).round(1).tolist())
        if name=='gain_growth':
            print('count',s.groupby('iso')[['population_count','completion_count','other_count']].mean().mean().round().tolist())
            print('pop only, predicted, shrinking', (s.agecount_late>0).sum(),(s.predicted>0).sum(),(s.agecount_late<=0).sum())
    print(pd.crosstab(g.gain,[g.agecount_late>0,g.pupils_late>0]))
    print(g.groupby(['iso','gain']).pupils_late.mean().unstack().dropna().shape)
s=p.query("measure=='survey' and gain==1 and pupils_late>0")
print(s.groupby('iso')[['pupils_late','agecount_late','pipeline','residual']].mean().median())
print(s.groupby('iso').size().nlargest())
print('population only vs combined',pd.crosstab(s.agecount_late>0,s.predicted>0))
print('among all',pd.crosstab(p.query("measure=='survey' and gain==1").predicted>0,p.query("measure=='survey' and gain==1").pupils_late>0))
print('shrinking cohort',s[s.agecount_late<=0].groupby('iso')[['pupils_late','agecount_late','pipeline','residual']].mean().mean())
print('matched')
q=p.query("measure=='survey'").assign(grows=lambda x:x.pupils_late>0,netgrows=lambda x:x.net>1e-9)
v=q.groupby(['iso','gain'])[['grows','netgrows','pupils_late','agecount_late','pipeline','residual']].mean().unstack().dropna()
print(v.mean())
print('count check',np.max(abs(s.roll3-s.roll2-s.population_count-s.completion_count-s.other_count)))
for measure,g in p.groupby('measure'):
    s=g[(g.gain==1)&(g.pupils_late>0)]
    m=s.groupby('iso')[['population_count','completion_count','other_count']].mean().mean()
    print(measure, (100*m/m.sum()).round(1).tolist())
    print('medians',s.groupby('iso')[['pupils_late','agecount_late','pipeline','residual']].mean().median().round(2).tolist())
    print('concentration',s.groupby('iso').mean(numeric_only=True).pipeline.nlargest(4))
rng=np.random.default_rng(523)
summaries=[]
for measure,g in p.groupby('measure'):
    for sample,s in [('all',g),('growth',g[g.pupils_late>0]),('after_gain',g[g.gain==1]),('growth_after_gain',g[(g.gain==1)&(g.pupils_late>0)])]:
        m=s.groupby('iso')[['pupils_late','agecount_late','pipeline','residual']].mean()
        b=m.to_numpy()[rng.integers(len(m),size=(10000,len(m)))].mean(axis=1)
        ratios=100*b[:,1:]/b[:,:1]
        for i,col in enumerate(m.columns[1:]):
            lo,hi=np.percentile(ratios[:,i],[2.5,97.5])
            summaries.append([measure,sample,len(s),len(m),col,m[col].mean(),m.pupils_late.mean(),100*m[col].mean()/m.pupils_late.mean(),lo,hi])
pd.DataFrame(summaries,columns=['measure','sample','n','countries','component','annual','total_annual','share','low','high']).to_csv('shares.csv',index=False)
print(pd.read_csv('shares.csv').query("sample=='growth_after_gain'").round(2))
