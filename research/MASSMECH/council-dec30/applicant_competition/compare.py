"""Recover fixed-own-status differences from published grouped means, not individual observations."""
import csv,sys,math
from itertools import product
from pathlib import Path
from statistics import NormalDist
from hashlib import sha256
root=Path(__file__).resolve().parent
assert sha256((root/'PLAN.md').read_bytes()).hexdigest()=='309c14fd5c13f0fda08000a2e8bb2576a4b209ad407ae9652a44f3138aa8a473'
if len(sys.argv)>1:
    assert sha256(Path(sys.argv[1]).read_bytes()).hexdigest()=='9fbceda905958df7745cd0847f6d71aca33acfc1c24fdb4f85e16f128624ef94'
def save(name,rows):
    if rows:
        with (root/name).open('w',newline='') as f:
            w=csv.DictWriter(f,fieldnames=rows[0],lineterminator='\n')
            w.writeheader()
            w.writerows(rows)
def pct(q):return round(q*100,8)
def spill(z,b,i,a):
    return a-b/2+(z-.75)*i
critical=NormalDist().inv_cdf(1-.05/(2*6))
h=.0005
audit,deltas,examples,limits=[],[],[],[]
with (root/'estimates.csv').open(newline='') as f:
    for row in csv.DictReader(f):
        label=row.pop('outcome')
        assert all(len(value.split('.')[1])==3 for value in row.values())
        data={k:float(v) for k,v in row.items()}
        x,b,i,a,m=[data[k] for k in ['x','b','i','a','low_mean']]
        low=x+b/4
        ok=abs(low-m)<=2.25*h+1e-12
        audit.append(dict(outcome=label,calculated_low_pct=pct(low),printed_low_pct=pct(m),
                          residual_pp=pct(low-m),tolerance_pp=pct(2.25*h),compatible=int(ok)))
        if not ok:continue
        u,v=[spill(z,b,i,a) for z in [0,1]]
        # Map rivals carrying a report to (own report status, published-cell estimate).
        observed={0:(1,x+b),1:(0,x),2:(1,x+b+v),3:(0,x+u)}
        assert all(0<=y<=1 for z,y in observed.values())
        assert math.isclose((observed[3][1]+3*observed[2][1])/4-low,a,abs_tol=1e-12)
        assert math.isclose(v-u,i,abs_tol=1e-12)
        for z in [0,1]:
            means=[val for own,val in observed.values() if z==own]
            entry=dict(outcome=label,own_report=z,low_pct=pct(means[0]),high_pct=pct(means[1]),change_pp=pct(means[1]-means[0]))
            for name,crit in [('rounding',0),('sensitivity',critical)]:
                intervals=[]
                for var in ['b','i','a']:
                    width=h+crit*(data['se_'+var]+h)
                    intervals.append([data[var]-width,data[var]+width])
                vertices=[spill(z,*pt) for pt in product(*intervals)]
                entry[name+'_low_pp']=pct(min(vertices))
                entry[name+'_high_pp']=pct(max(vertices))
            deltas.append(entry)
        # For a constant own effect d, latent mean without report at m equals observed-z*d.
        lower=max(y-1 if z else -y for z,y in observed.values())
        upper=min(y if z else 1-y for z,y in observed.values())
        limits.append(dict(outcome=label,min_constant_own_pp=pct(lower),max_constant_own_pp=pct(upper)))
        for delta in [0,upper/2]:
            for rivals,(z,y) in observed.items():
                y0=y-z*delta
                y1=y0+delta
                assert min(y0,y1)>=0 and max(y0,y1)<=1
                assert math.isclose((y0,y1)[z],y,abs_tol=1e-12)
                examples.append(dict(outcome=label,assumed_own_pp=pct(delta),rivals=rivals,
                   without_pct=pct(y0),with_pct=pct(y1),observed_status=z,observed_pct=pct(y)))
save('audit.csv',audit)
save('contrasts.csv',deltas)
save('compatible.csv',limits)
save('examples.csv',examples)
print('Normal critical value',critical,'compatible mean checks',sum(r['compatible'] for r in audit))
