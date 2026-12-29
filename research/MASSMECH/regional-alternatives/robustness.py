"""Exploratory diagnostics after the two locked network comparisons."""
from policy import *
ix,b=network('border')
ids=x.index[ix]
A=normalize(b)
near=pd.read_csv(D/'data/nearby.csv')
c=pd.DataFrame(0.,index=ids,columns=ids)
for one,two in near.values:c.loc[one,two]=1.
B=c.values
assert (A*B).sum()==0
ok=B.sum(1)>0
B=B/np.maximum(1,B.sum(1,keepdims=True))
loo=[]
for k,code in enumerate(ids):
    allow=np.arange(len(ix))!=k
    allow&=b[:,allow].sum(axis=1)>0
    row=analyze(ix[allow],b[allow][:,allow],2024,False)
    loo.append(dict(drop=code,**row))
save(pd.DataFrame(loo),'drop_country')

years=np.arange(2003,2025);t=years-1998
events=event[ix]; law=y[ix]
target=events[:,t]
previous=law[:,t-1]
past=np.maximum.reduce([events[:,t-j] for j in (2,3,4)])
control=preannual(ids,years)
adjacent=np.stack([A@control[:,:,k] for k in range(control.shape[2])],axis=2)
history=(previous[:,:,None]==np.unique(previous)).astype(float)
ctrl=np.concatenate([history,past[:,:,None],control],axis=2)
ids_reg=region[ids].values
sensitivity=[]
def fit(tag,keep,Z,regs,Y=target,peer=past):
    res=operators(ids_reg[keep],Z[keep])
    dep=res(Y[keep])
    X=np.stack([res(g[keep]) for g in regs],axis=1)
    beta=10*np.linalg.lstsq(X,dep,rcond=None)[0]
    sensitivity.append(dict(model=tag,systems=keep.sum(),events=int(Y[keep].sum()),border=beta[0],nearby=beta[1] if len(beta)==2 else None))
all_=np.ones(len(A),bool)
fit('original',all_,ctrl,[A@past])
fit('common_sample',ok,ctrl,[A@past])
fit('distance_comparison',ok,ctrl,[A@past,B@past])
fit('neighbour_development',ok,np.concatenate([ctrl,adjacent],axis=2),[A@past,B@past])
fit('no_lagged_policy_controls',ok,control,[A@past,B@past])
fit('earlier_only',ok,ctrl,[A@np.maximum(events[:,t-3],events[:,t-4]),B@np.maximum(events[:,t-3],events[:,t-4])])
fit('one_to_three',ok,ctrl,[A@np.maximum.reduce([events[:,t-j] for j in (1,2,3)]),B@np.maximum.reduce([events[:,t-j] for j in (1,2,3)])])
fit('income_reported',np.isfinite(a.inc.unstack().loc[ids,1999:2023].to_numpy()).all(axis=1)&ok,ctrl,[A@past,B@past])
save(pd.DataFrame(sensitivity),'sensitivity')
out=[]
for k,j in zip(*np.where(target>0)):
    for r in np.flatnonzero((A[k]>0)&(past[:,j]>0)):
        when=np.where(events[r,t[j]-4:t[j]-1]>0)[0]+t[j]-4
        out.append(dict(follower=ids[k],year=years[j],start=law[k,t[j]-1],end=law[k,t[j]],
                earlier=ids[r],earlier_year=' '.join(map(str,when+1998)),earlier_end=' '.join(map(str,law[r,when])),
                same=bool((law[r,when]==law[k,t[j]]).any())))
save(pd.DataFrame(out),'border_sequences')
print(pd.DataFrame(sensitivity).round(3).to_string(index=False))
r=pd.DataFrame(loo);print(r.sort_values('points_per_10pp').iloc[[0,-1]].to_string(index=False))
