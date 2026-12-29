import numpy as np
import pandas as pd
from scipy.stats import rankdata
stocks=pd.read_csv('stocks.csv').pivot(index=['code','year'],columns='stage',values='pct')
panel=stocks.join(pd.read_csv('productivity.csv.gz').set_index(['code','year']))
later=panel.reset_index()
later.year-=10
d=panel.join(later.set_index(['code','year']),rsuffix='_later').dropna().reset_index()
ref=pd.read_csv('paired_ranks.csv').set_index('stage')
idx,codes=pd.factorize(d.code)
assert len(d)==267 and len(codes)==134
groups=[np.where(d.year==y)[0] for y in d.year.unique()]
assert len(groups)==2 and len(set(d.year)&set(d.year+10))==0
def stats(z):
    blocks=[]
    for g in groups:
        ranks=rankdata(z[:,:,g],axis=2)/len(g)
        blocks.append(ranks-ranks.mean(axis=2,keepdims=True))
    a=np.concatenate(blocks,axis=2)
    a/=np.linalg.norm(a,axis=2,keepdims=True)
    r=a@a.transpose(0,2,1)
    x,y,c=r[:,0,2],r[:,1,3],r[:,0,1]
    f=(r[:,0,3]-c*y)/np.sqrt((1-c*c)*(1-y*y))
    b=(r[:,1,2]-c*x)/np.sqrt((1-c*c)*(1-x*x))
    return np.array([x,y,c,f,b,f-b]).T
rng=np.random.default_rng(291226)
rows=[]
for stage in stocks:
    cols=[stage,'productivity',stage+'_later','productivity_later']
    obs=stats(d[cols].values.T[None,:,:])[0]
    assert np.allclose(obs[3:],ref.loc[stage,['forward','reverse','difference']].values.astype(float))
    x,y,c=2*np.sin(np.pi*obs[:3]/6)
    traits=rng.normal(size=(2000,2,len(codes)))
    noise=rng.normal(size=(2000,4,len(d)))
    for scenario,u,v in [('equal',(x+y)/2,(x+y)/2),('distinct',x,y)]:
        assert 0<u<1 and 0<v<1
        rho=np.clip(c/np.sqrt(u*v),-1,1)
        a=traits[:,0,idx]
        b=rho*a+np.sqrt(1-rho*rho)*traits[:,1,idx]
        z=noise*np.sqrt(1-np.array([u,v,u,v]))[None,:,None]
        z[:,::2]+=np.sqrt(u)*a[:,None,:]
        z[:,1::2]+=np.sqrt(v)*b[:,None,:]
        sim=stats(z)
        gap=sim[:,-1]
        frac=(gap>=obs[-1]).mean()
        row=dict(stage=stage,scenario=scenario,trait_r=rho,requested_r=c/np.sqrt(u*v),
                 lo=np.quantile(gap,.025),hi=np.quantile(gap,.975),fraction=frac,
                 mcse_fraction=np.sqrt(frac*(1-frac)/len(gap)),mcse_mean=gap.std(ddof=1)/np.sqrt(len(gap)))
        for k,o,m in zip(['school_auto','prod_auto','initial','forward','reverse','gap'],obs,sim.mean(axis=0)):
            row['obs_'+k]=o
            row['sim_'+k]=m
        rows.append(row)
pd.DataFrame(rows).to_csv('simulation.csv',index=False)
