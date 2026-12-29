"""Post-protocol calibration and matched transport sensitivity. Keep original runs."""
import numpy as np
import pandas as pd
from pathlib import Path
import sys
if sys.argv[1]=='transport':
    import replay as r
    # Remove only the decade component of the artificial nuisance. Keep identical draws.
    r.nuis=r.Z[:,1:3]@r.beta[1:3]
    info=r.setup(transport=True)
    pos=np.zeros(r.R); neg=pos.copy()
    for i in range(13800):
        for ids in np.array_split(np.random.default_rng(90210+i).permutation(r.C),6):
            z=r.fit(info,ids)[1:1+r.R]
            pos+=z>1
            neg+=z< -1
    print('transport without decade nuisance',pos.mean()/82800,neg.mean()/82800)
    pd.DataFrame(dict(positive=pos/82800,negative=neg/82800)).to_csv('transport_sensitivity.csv',index=False)
else:
    # Independent evaluation signs; original null used only as a calibration distribution.
    src=Path('macro.py').read_text().split('names=[]')[0]
    exec(src.replace('291229','291230'))
    old=np.load('macro_draws.npz')
    out=[sim(d,key) for key,d in a.groupby('key')]
    z,p,_=[np.stack(v) for v in zip(*out)]
    null=np.abs(old['z'][:,0])
    empirical=np.stack([(R+1-np.searchsorted(np.sort(base),abs(scores),side='left'))/(R+1)
                        for base,scores in zip(null,z)])
    rows=[]
    for label,probs in [('t',p),('simulated',empirical)]:
        for k,target in enumerate(levels):
            joint=holm(probs[:,k])
            single=[]
            for i in range(len(names) if 'names' in globals() else 16):
                v=probs[:,0].copy()
                v[i]=probs[i,k]
                single.append(holm(v)[i])
            direction=(z[:,k]>0)|(k==0)
            for key,v in [('any',joint.any(0)),('all_active',(joint&direction).mean(0)),
                          ('single_active',(np.stack(single)&direction).mean(0))]:
                rows.append(dict(method=label,target=target,metric=key,rate=v.mean(),mcse=v.std(ddof=1)/np.sqrt(R)))
    r=pd.DataFrame(rows)
    print(r.query('target==0 or target==.1'))
    r.to_csv('calibration.csv',index=False)
