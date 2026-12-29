"""Check the feature calculator against direct masked Pearson correlations on simple inputs."""
import os,sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'pilot'))
import pilot as model
import numpy as np

ri,region,y,mask=model.load_design()
t,c=np.indices(y.shape)
# These deterministic test signals exercise code only. They represent no countries or agents.
a=np.stack([np.cos((c+1)*(j+2)/87.+(j+1)*t/8.)+.01*c*j+.015*t for j in range(5)])
checks=0
for stage in mask:
    for data in [slice(0,13),slice(13,26)]:
        x=a[:,data,:]
        m=mask[stage][:,data,:].astype(bool)
        v,n=model.features(x[None,:,:,:],m.astype(float),ri,region)
        vals=dict(zip(n,v[0]))
        def comp(name,f,g):
            global checks
            use=np.isfinite(f)&np.isfinite(g)
            assert use.sum()==n[name]
            np.testing.assert_allclose(np.corrcoef(f[use],g[use])[0,1],vals[name],rtol=0,atol=1e-9)
            checks+=1
        z=np.where(m,x,np.nan)
        for j,name in enumerate(model.FIELDS):
            for k,name2 in enumerate(model.FIELDS):
                if j<k:
                    comp(name+'_'+name2,z[j],z[k])
                comp(name+'_lag_'+name2,z[j,:-1],z[k,1:])
        other=np.full_like(z[0,:-1],np.nan)
        for i in range(len(ri)):
            subset=(ri==ri[i])&(np.arange(len(ri))!=i)
            for j in range(len(other)):
                row=z[0,j,subset]
                row=row[np.isfinite(row)]
                if row.size:
                    other[j,i]=row.mean()
        comp('peerE_lag_E',other,z[0,1:])
        # Invariance to changing a cell wherever the observation is missing.
        v2,_=model.features(np.where(m,x,9876.0)[None,...],m.astype(float),ri,region)
        np.testing.assert_array_equal(v,v2)
print('Verified',checks,'correlations and six missing-cell invariance checks.')
