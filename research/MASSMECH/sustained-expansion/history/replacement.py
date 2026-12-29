"""Inspect local reproduction implied by the equations, independent of random draws.
Post-result diagnostic. All states are increments over the stationary reference system.
"""
from pathlib import Path
from hashlib import sha256
import numpy as np
import pandas as pd
D=Path(__file__).resolve().parent
assert sha256((D.parent/'simulation'/'experiment.py').read_bytes()).hexdigest()=='eacc56219c15d79840e410f36587524eaa5f0826b0876215d11f98be5059975b'
modes=['full','no_productivity','no_position','no_floor','no_government','no_employer','none']
root=(.1+np.sqrt(.01+4*.18*1.4716*.1))/(2*.18*1.4716)
rows=[]
e0=1e-6
for model in modes:
    prod,pos,floor,gov,firm=[float(model not in (opt,'none')) for opt in modes[1:6]]
    for g in [.5,1.,1.5,root]:
        # One unit each of extra attendance and places, maintained long enough
        # to set graduate, wage and eligibility stocks to conditional steady levels.
        Q=.8
        Y=.8*prod*Q
        W=firm*g*(.55*Y-.12*Q)
        R=firm*floor*g*.55*Q
        Dstar=g*(.4*pos+.48*Y+.16*gov)+firm*(.9*W+.85*floor*R)
        Istar=gov*g*(.18*(Dstar-1)+.125*Y)
        if model=='full':
            assert abs(Dstar-1.4716*g)<1e-12
            assert abs(Istar-(.18*1.4716*g*g-.10*g))<1e-12
        for stage,lag in [('primary',6),('upper_secondary',3),('tertiary',4)]:
            q,w,r,d,k=np.array([Q,W,R,Dstar,1])*e0
            attendance=[e0]*lag
            for t in range(25):
                q=.88*q+.12*.8*attendance[-lag]
                y=prod*.8*q
                w=.65*w+.35*firm*g*(.55*y-.12*q)
                r=.7*r+.3*firm*floor*g*.55*q
                new_k=.9*k+gov*g*(.18*(d-k)+.125*y)
                target=g*(.4*pos*attendance[-1]+.48*y+.16*gov*k)+firm*(.9*w+.85*floor*r)
                d=.35*d+.65*target
                k=new_k
                if t==0:
                    assert np.isclose(k/e0,.9+Istar,rtol=1e-11)
                    assert np.isclose(d/e0,Dstar,rtol=1e-11)
                # Local region with slack affordability, no clipping or shocks.
                assert max(abs(k),abs(d))<.01
                attendance.append(min(d,k))
            if model=='full' and g==root:
                assert np.allclose(np.array(attendance)/e0,1.,atol=1e-9)
            rows.append(dict(level=stage,mode=model,response=g,at_reference_boundary=g==root,demand_per_extra=Dstar,
                new_capacity_per_extra=Istar,net_capacity_per_extra=Istar-.1,
                extra_enrolment_after_25_per_extra=attendance[-1]/e0))
a=pd.DataFrame(rows)
a.to_csv(D/'replacement.csv',index=False,float_format='%.10g')
print(a.query("mode=='full' and level=='upper_secondary'").round(4).to_string(index=False))
