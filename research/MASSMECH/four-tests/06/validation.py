"""Separate-history negative control. See VALIDATION_PROTOCOL.md."""
import run_new as r
import numpy as np
import pandas as pd
from hashlib import sha256
from pathlib import Path
assert sha256(Path("VALIDATION_PROTOCOL.md").read_bytes()).hexdigest()=="30624bc1924f987565c4f8696f719fbeeb40e7b4a6552329b53637799065b233"
A0,C0=(r.L@r.idio).toarray(), (r.L@r.common).toarray()
theta=np.log1p(.02)*(r.asia*1.-r.africa)[:,None]
rows=[]
for block in range(r.BLOCKS):
    tr,A,C=r.prepare(block)
    def draw(key):
        z=r.stream(block,key).standard_normal((r.G,r.EVAL))
        f=r.stream(block,key+1).standard_normal((C.shape[1],r.EVAL))
        return (np.sqrt(.5)*(A@z)+.5*(C@f),
                np.sqrt(.5)*(A0@z)+.5*(C0@f))
    a,araw=draw(101)
    b,braw=draw(103)
    x=theta+a
    y={'A':x,'B_shared_controls':theta+braw+(a-araw),'B':theta+b,'truth':theta}
    w=r.norm(r.w*tr); q=r.norm(r.w*(~tr))
    def by_group(v):
        def m(g):
            return r.norm(w*g)@x
        return np.where(v[:,None],m(v),m(~v))
    ref=w@x
    # Explicit in-sample comparison of all 15 splits for a check on the fast search.
    candidates=np.stack([by_group(m) for m in r.masks])
    loss=np.sum(w[None,:,None]*(x-candidates)**2,axis=1)
    chosen=loss.argmin(axis=0)
    rules={'Asia':by_group(r.asia),'learned':candidates[chosen,:,np.arange(r.EVAL)].T,
           'shrink':.5*(ref+np.stack([r.norm(w*(r.rid==k))@x for k in range(5)])[r.rid])}
    comparison,truth,_=r.scoring(tr)(x,theta)
    for method,z in rules.items():
        gains={s:1e4*(q@((t-ref)**2-(t-z)**2)) for s,t in y.items()}
        np.testing.assert_allclose(gains['A'],1e4*comparison[r.METHODS.index(method)],atol=1e-8)
        np.testing.assert_allclose(gains['truth'],1e4*truth[r.METHODS.index(method)],atol=1e-8)
        for k,t in y.items():
            np.testing.assert_allclose(gains[k]-gains['truth'],2e4*(q@((z-ref)*(t-theta))),atol=1e-8)
        for left,right in [('A','B'),('A','B_shared_controls'),('B_shared_controls','B'),('A','truth'),('B_shared_controls','truth'),('B','truth')]:
            gains[left+' minus '+right]=gains[left]-gains[right]
        for k,g in gains.items():
            assert len(g)==250 and np.isfinite(g).all()
            rows.append((method,block,k,g.mean()))
df=pd.DataFrame(rows,columns=['method','block','target','gain'])
df.to_csv('validation_blocks.csv',index=False)
v=df.groupby(['method','target']).gain.agg(['mean','sem','size']).reset_index()
assert (v['size']==80).all()
v['low']=v['mean']-1.96*v['sem']
v['high']=v['mean']+1.96*v['sem']
v.to_csv('validation.csv',index=False)
print(v.query("method=='learned'").round(4).to_string(index=False))
