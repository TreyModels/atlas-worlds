from run268 import *
from scipy.stats import false_discovery_control

folder=Path('screen')
folder.mkdir(exist_ok=True)
d=pd.read_csv('review/estimates.csv')
assert len(d)==4380 and d.p.count()==3869
def adjust(df):
    ps=df.p.fillna(1).values
    order=np.argsort(ps)
    mult=np.minimum(1,np.maximum.accumulate(ps[order]*np.arange(len(ps),0,-1)))
    df['holm_all']=mult[np.argsort(order)]
    df['by_all']=false_discovery_control(ps,method='by')
    df['bh_all']=false_discovery_control(ps,method='bh')
    return df
adjust(d)
d['original_rank']=d.p.rank(method='min')
d['source_row']=d.index+2
d['screen']=np.where(d.holm_all<.05,'Holm',np.where(d.by_all<.05,'BY only',np.where(d.bh_all<.05,'BH only','Other')))
d.to_csv(folder/'global.csv',index=False)
print(d.screen.value_counts(),flush=True)
def finance():
    f=pd.read_csv(R/'spending-offsets/accounts/balanced_dates.csv')
    f=f[f.unflagged&f.pair&~f.inconsistent&(f.g0>0)&(f.g1>0)&(f.h0>0)&(f.h1>0)]
    print('source',f.source.value_counts().to_dict(),flush=True)
    for st,g in f.groupby('stage'):
        z=g.rename(columns={'start':'year'}).merge(g[['code','start','source','g0','h0','g1','h1']].rename(columns={'start':'end','g0':'gcheck','h0':'hcheck','g1':'g2','h1':'h2'}),on=['code','end','source'],validate='one_to_one')
        z=z[np.isclose(z.g1,z.gcheck)&np.isclose(z.h1,z.hcheck)].copy()
        z['arm']=flag((z.g1<z.g0)&(z.g2>z.g1),(z.g1<z.g0)&(z.g2<=z.g1))
        z['pre']=100*np.log(z.h1/z.h0)
        z['post']=100*np.log(z.h2/z.h1)
        print(st,z.groupby('arm').code.nunique().to_dict(),flush=True)
        test(103,st+' recovery vs continuing cuts',z,'log')
        test(103,st+' recovery vs continuing cuts excluding USA',z[z.code!='USA'],'log')
        z=z[z.source=='oecd']
        test(103,st+' recovery vs continuing cuts source oecd',z,'log')
    f=pd.DataFrame(results)
    f.to_csv(folder/'finance.csv',index=False)
    print(f.round(2),flush=True)
    results.clear()
    details.clear()
def replicate():
    q=d.copy()
    q=q[q.ID!='M103']
    f=pd.read_csv(folder/'finance.csv') if (folder/'finance.csv').stat().st_size>2 else pd.DataFrame(columns=['contrast'])
    f=f[~f.contrast.str.contains('excluding|source')]
    if len(f):
        q=pd.concat([q,f],ignore_index=True)
    omitted=4380-len(q)
    assert omitted>=0
    corr=adjust(pd.concat([q,pd.DataFrame({'p':[np.nan]*omitted})],ignore_index=True))
    corr.to_csv(folder/'corrected.csv',index=False)
    print('corrected',len(corr),corr.p.count(),(corr.holm_all<.05).sum(),(corr.by_all<.05).sum(),(corr.bh_all<.05).sum(),flush=True)
if __name__=='__main__':
    finance()
    replicate()
