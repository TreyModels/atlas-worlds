"""Post-result check of five equally long retrospective windows on common calendar years."""
from policy import *
ix,net=network('border')
ids=x.index[ix]
years=np.arange(2006,2025)
t=years-1998
events=event[ix]
prev=y[ix][:,t-1]
control=np.concatenate([(prev[:,:,None]==np.unique(prev)).astype(float),
             np.maximum.reduce([events[:,t-j] for j in (2,3,4)])[:,:,None], preannual(ids,years)],axis=2)
res=operators(region[ids].values,control)
target=res(events[:,t])
leads=[np.maximum.reduce([events[:,t-j] for j in range(one,one+3)]) for one in range(1,6)]
def slopes(m):
    P=m/m.sum(axis=-1,keepdims=True)
    out=[]
    for r in leads:
        v=res(P@r)
        out.append(10*(v@target)/(v*v).sum(axis=-1))
    return np.stack(out,axis=-1)
observed=slopes(net)
g=info.iloc[ix].reset_index(drop=True)
blocks=[z.index.to_numpy() for _,z in g.groupby(['region','band']) if len(z)>1]
rng=np.random.default_rng(298011)
idx=np.tile(np.arange(len(ix)),(1999,1))
for b in blocks:idx[:,b]=b[np.argsort(rng.random((len(idx),len(b))),axis=1)]
z=np.vstack([slopes(net[block[:,:,None],block[:,None,:]]) for block in np.array_split(idx,45)])
# Use fully symmetric centring and scaling across the observed and randomised layouts.
all_=np.vstack([observed,z])
std=np.abs((all_-all_.mean(0))/all_.std(0))
q=(std>=std[0]).mean(axis=0)
maxp=(std.max(axis=1)[:,None]>=std[0]).mean(axis=0)
out=pd.DataFrame(dict(window=[f'{j} to {j+2}' for j in range(1,6)],systems=len(ids),events=int(events[:,t].sum()),
                       points_per_10pp=observed,reference=q,maximum_adjusted=maxp))
print(out.to_string(index=False))
save(out,'lag_check')
save(pd.DataFrame(z,columns=out.window),'lag_draws')
