import pandas as pd,numpy as np
d=pd.read_csv('splits.csv')
assert len(d)==5472 and not d.duplicated(['draw','board','split']).any()
x=d[d.split!='original'].copy()
assert np.allclose(x.rho+x.home,.30)
assert (d.passed==(d.pre_share.between(.15,.30)&d.post_share.between(.2,.4)&d.R2zk.between(.08,.17)&d.pre_ratio.between(2.5,6)&(d.local_demand<.9))).all()
common=x.groupby('draw').passed.all()
keep=common.index[common]
d['common']=d.draw.isin(keep)
d['neg']=d.beta<=0;d['below']=d.shortfall>0;d['wealth_pass']=d.R2zk.between(.08,.17);d['post_pass']=d.post_share.between(.2,.4)
fields='R2zk gap fixed everyone decile T S Sstar overlap beta shortfall poor10 rich10 poor40 rich40'.split()
def summarize(t):
 g=t.groupby(['board','split'])
 return g[fields].median().join(g[['passed','neg','below','wealth_pass','post_pass']].sum()).join(g.size().rename('n'))
s=pd.concat({k:summarize(t) for k,t in [('all',d),('screened',d[d.passed]),('common',d[d.common])]})
s.to_csv('summary.csv')
print(s.loc[('common',.846)].round(4).to_string())
print(s.loc[('all',.846)][['gap','fixed','R2zk','passed','post_pass','wealth_pass']])
print(s.loc[('screened',.73)][['gap','fixed','R2zk','passed']])
result=[]
for label,ids in [('all',d.draw.unique()),('common',keep)]:
 for b,t in d[d.draw.isin(ids)].groupby('board'):
  for v in fields:
   y=t.pivot(index='draw',columns='split',values=v)
   delta=y.G-y.A
   result.append([label,b,v,*delta.quantile([.05,.5,.95]),(delta<0).sum(),len(delta)])
out=pd.DataFrame(result,columns=['subset','board','measure','q05','median','q95','decreases','n'])
out.to_csv('G_minus_A.csv',index=False)
print(out.query("subset=='common' and board==.846").round(5))
z=d[d.common].pivot(index=['draw','split'],columns='board',values='gap')
print('boarding', (z[.73]-z[.846]).groupby('split').median())
