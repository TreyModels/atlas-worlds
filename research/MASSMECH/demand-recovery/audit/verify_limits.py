"""Software-only checks with identical deterministic inputs in all seven branches."""
import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'pilot'))
import pilot as model
import numpy as np

ri,region,y,mask=model.load_design()
# Obtain dimensions and types from a stream outside the study. Replace all values.
u=model.shocks(700,700,region.shape[1])
for k,v in u.items():
    v.fill(0)
for k,v in {'start':.5,'priv':.2,'quality':1.,'response':1.,'pulse':1.,'regional':1.}.items():
    u[k].fill(v)
for stage in model.BOUNDS:
    u['strength'].fill(0.)
    raw,ends=model.histories(stage,u,ri,region,y)
    # No interventions: labels are irrelevant. Masking and stress must also agree.
    assert np.isfinite(raw).all() and np.isfinite(ends).all()
    np.testing.assert_allclose(raw,np.broadcast_to(raw[0],raw.shape),atol=1e-13,rtol=0)
    stress,endstress=model.histories(stage,u,ri,region,y,blend=.75)
    np.testing.assert_allclose(stress,raw,rtol=0,atol=1e-13)
    for phase in range(2):
        _,off=model.histories(stage,u,ri,region,y,off=phase)
        np.testing.assert_allclose(off[:,phase],ends[:,phase],rtol=0,atol=1e-13)
    u['strength'].fill(1.)
    raw,ends=model.histories(stage,u,ri,region,y)
    # With the same initial intervention, no trace of the later label until its start.
    early=raw[:,:,:13,:].reshape(7,7,5,13,187)
    np.testing.assert_allclose(early,np.repeat(early[:,0:1],7,axis=1),rtol=0,atol=1e-13)
    # A pure common blend must collapse all labels to a single history.
    uniform,_=model.histories(stage,u,ri,region,y,blend=1.)
    np.testing.assert_allclose(uniform,np.broadcast_to(uniform[0],uniform.shape),rtol=0,atol=1e-13)
    # All initial values are at the midpoint and measurement error has been set to zero.
    level=np.mean(model.BOUNDS[stage])+raw[:,0].cumsum(1)
    assert level.min()>=.015-1e-12 and level.max()<=.999+1e-12
    np.testing.assert_allclose(level[:,[12,25]].mean(-1),ends,rtol=0,atol=1e-13)
print('All three levels passed zero-impulse, phase timing, common blend and stock checks.')
