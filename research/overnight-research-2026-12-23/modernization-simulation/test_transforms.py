import numpy as np
from pathlib import Path
p=Path(__file__).parent/'run.py';s=p.read_text();s=s[s.index('def trans(a):'):s.index('p0=d[')];g={'np':np};exec(s,g)
a=np.array([[2.,8.,25.,110.,9.,45.],[3.,12.,8.,180.,10.,95.]])
for x in [a,np.broadcast_to(a,(8,2,6)).copy()]:
 y=g['inverse'](g['trans'](x));np.testing.assert_allclose(x,y,rtol=1e-12,atol=1e-12)
 b=x.copy();b[...,3]=170.;assert np.all(g['inverse'](g['trans'](b))[...,3]>100)
print('PASS 2D and 3D round trip; GER >100 retained')
