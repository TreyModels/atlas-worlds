"""Did a reported extension tend to follow an earlier one in a connected system?"""
from models import *
from scipy.linalg import qr
raw=pd.read_csv(D/'data/duration.csv')
x=raw.pivot(index='code',columns='year',values='years').reindex(columns=range(1998,2026))
x=x[x.gt(0).all(axis=1)]
links=pd.read_csv(D/'data/links.csv')
a=panel().query("stage=='primary'").set_index(['code','year'])
region=a.region.groupby(level=0).first()
first=a.inc.unstack().loc[x.index,1998:2002].mean(axis=1)
bins=first.gt(first.groupby(region).transform('median')).astype(int).where(first.notna(),2)
info=pd.DataFrame(dict(code=x.index,region=region[x.index].values,band=bins.values))
info['extensions']=((x.diff(axis=1)>=1)&(x.shift(-1,axis=1)>=x)).sum(axis=1).values
info['border']=False;info['language']=False
y=x.values
event=np.zeros_like(y,dtype=float)
event[:,1:-1]=((np.diff(y,axis=1)[:,:-1]>=1)&(y[:,2:]>=y[:,1:-1]))
def network(name):
    pairs=links[links.contig==1] if name=='border' else links[links.contig.eq(0)&links.comlang_off.eq(1)]
    b=pd.DataFrame(0.,index=x.index,columns=x.index)
    for i,j in pairs[['iso_o','iso_d']].values:
        if i in b.index and j in b.index:b.loc[i,j]=b.loc[j,i]=1
    idx=b.sum(axis=1).values>0
    info[name]=idx
    return np.flatnonzero(idx),b.values[idx][:,idx]
def normalize(b):return b/b.sum(axis=1,keepdims=True)
def preannual(ids,years):
    data=[]
    for k in ['inc','urban','fertility','wage_emp']:
        v=a[k].unstack().loc[ids,years-1].to_numpy()
        data.extend([v,np.isnan(v).astype(float)])
    growth=a.inc.unstack().loc[ids,years-1].to_numpy()-a.inc.unstack().loc[ids,years-4].to_numpy()
    data.extend([growth,np.isnan(growth).astype(float)])
    return np.stack([np.where(np.isnan(d),np.nanmedian(d,axis=0),d) for d in data],axis=-1)
def operators(groups,control):
    # Balanced panel. Remove country means and region x year means by exact projections.
    mat=np.eye(len(groups))
    for r in np.unique(groups):
        z=np.flatnonzero(groups==r)
        mat[np.ix_(z,z)]-=1/len(z)
    def remove(t):
        T=mat@(t-t.mean(axis=-1,keepdims=True))
        return T.reshape(*t.shape[:-2],-1)
    x0=remove(control.transpose(2,0,1)).T
    good=np.linalg.norm(x0,axis=0)>1e-8
    x0=x0[:,good]/np.linalg.norm(x0[:,good],axis=0)
    q,r,_=qr(x0,mode='economic',pivoting=True)
    Q=q[:,np.abs(r.diagonal())>1.e-8]
    def residual(t):
        v=remove(t)
        return v-(v@Q)@Q.T
    return residual
def analyze(ix,net,cut=2024,full=True):
    years=np.arange(2003,cut+1);t=years-1998
    ids=x.index[ix]; reg=region[ids].values
    law=y[ix];ext=event[ix]
    now=ext[:,t];past=np.maximum.reduce([ext[:,t-j] for j in (2,3,4)])
    prior=law[:,t-1]
    ctrl=np.concatenate([(prior[:,:,None]==np.unique(prior)).astype(float),past[:,:,None],preannual(ids,years)],axis=2)
    residual=operators(reg,ctrl)
    u=residual(now)
    def slope(exposure):
        v=residual(exposure)
        return (v@u)/np.sum(v*v,axis=-1)
    adj=normalize(net)
    xp=adj@past
    row=dict(systems=len(ix),regions=len(set(reg)),rows=now.size,extensions=int(now.sum()),links=int(net.sum()/2),
            from_year=int(years[0]),to_year=int(cut),exposure_sd=np.std(residual(xp)),points_per_10pp=10*slope(xp))
    if cut<2024:
        future=np.maximum.reduce([ext[:,t+j] for j in (2,3,4)])
        row['future_per_10pp']=10*slope(adj@future)
    if not full:return row
    # Each extension episode gives a directed potential exposure. Same observed destination
    # and a peer increase in at least one of the preceding three eligible years.
    seen=np.zeros((len(ix),len(ix)))
    same=np.zeros_like(seen)
    for k in t:
        donor=ext[:,k-4:k-1].astype(bool)
        seen+=now[:,k-t[0],None]*donor.any(1)[None,:]
        same+=now[:,k-t[0],None]*((law[:,k,None,None]==law[None,:,k-4:k-1])&donor[None,:,:]).any(2)
    def stat(g):
        hits=np.sum(g*same,axis=(-1,-2)); all_=np.sum(g*seen,axis=(-1,-2))
        return hits,all_,np.divide(hits,all_,out=np.full(np.shape(hits),np.nan),where=all_>0)
    hits,total,ratio=stat(net)
    row.update(exact=int(hits),opportunities=int(total),same_destination=ratio)
    rng=np.random.default_rng(296018)
    labels=info.iloc[ix].reset_index(drop=True)
    blocks=[z.index.to_numpy() for _,z in labels.groupby(['region','band']) if len(z)>1]
    row['relabellable']=sum(map(len,blocks))
    order=np.tile(np.arange(len(ix)),(1999,1))
    for block in blocks:order[:,block]=block[np.argsort(rng.random((len(order),len(block))),axis=1)]
    sim=[]
    for idx in np.array_split(order,40):
        b=net[idx[:,:,None],idx[:,None,:]]
        p=10*slope((b/b.sum(axis=2,keepdims=True))@past)
        sim.extend(zip(p,stat(b)[2]))
    z=pd.DataFrame(sim,columns=['points_per_10pp','same_destination'])
    val=row['points_per_10pp']
    lower,upper=np.quantile(z.points_per_10pp,[.025,.975])
    p=min(1,2*(1+min((z.points_per_10pp>=val).sum(),(z.points_per_10pp<=val).sum()))/2000)
    row.update(p_reference=p,ref_low=lower,ref_high=upper,ref_median=z.points_per_10pp.median(),
               destination_ref_median=z.same_destination.median(),dest_low=z.same_destination.quantile(.025),dest_high=z.same_destination.quantile(.975))
    cases=pd.DataFrame(dict(code=np.repeat(ids,len(t)),year=np.tile(years,len(ix)),previous=prior.ravel(),current=law[:,t].ravel(),
                      extended=now.ravel(),earlier_peer_fraction=xp.ravel()))
    return row,z,cases

if __name__=="__main__":
    rows=[];sensitivity=[];draws=[];cases=[]

    for name in ['border','language']:
        ix,b=network(name)
        row,z,c=analyze(ix,b)
        rows.append(dict(network=name,**row));draws.append(z.assign(network=name));cases.append(c.assign(network=name))
        sensitivity.append(dict(network=name,omitted='none, symmetric time check',**analyze(ix,b,2020,False)))
        for reg in sorted(set(info.iloc[ix].region)):
            ok=info.iloc[ix].region.ne(reg).values
            sensitivity.append(dict(network=name,omitted=reg,**analyze(ix[ok],b[ok][:,ok],2024,False)))
    r=pd.DataFrame(rows)
    order=r.p_reference.sort_values()
    r['holm']=np.minimum(1,(order*np.array([2,1])).cummax())
    save(r,'policy');save(pd.concat(cases),'policy_cases'); save(pd.concat(draws),'policy_random');save(info,'policy_roster')
    save(pd.DataFrame(sensitivity),'policy_checks')
    print(r.T.to_string())
    print(pd.DataFrame(sensitivity).query("to_year==2020").to_string(index=False))
