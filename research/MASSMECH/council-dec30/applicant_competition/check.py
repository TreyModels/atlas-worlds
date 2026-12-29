#!/usr/bin/env python3
"""Replay Carranza et al. (2022), AER Table 4, pp. 3570–71, using aggregate cells.

Run python3 check.py [paper.pdf]
Python 3.9+ standard library. Optional PDF argument verifies version only.
The table was manually transcribed. All outputs are proportions, not percent.
https://www.harambee.co.za/wp-content/uploads/2023/10/job-search-AER.pdf#page=25
Underlying protocol: Council/applicant_competition/PLAN.md
SHA256 309c14fd5c13f0fda08000a2e8bb2576a4b209ad407ae9652a44f3138aa8a473
"""
import argparse
from decimal import Decimal as D
import hashlib
import itertools
import json
from pathlib import Path
from statistics import NormalDist

PDF_SHA = '9fbceda905958df7745cd0847f6d71aca33acfc1c24fdb4f85e16f128624ef94'
# x = panel A reference mean, low = B reference mean, b = certificate gap,
# i = gap × high intensity, a = panel B high intensity for the mean of four.
# Panel A uses two-way (résumé, vacancy) SEs. B uses robust vacancy-row SEs.
CELL = {
    'response':  dict(x='0.130', low='0.134', b='0.015', sb='0.009',
                      i='-0.027', si='0.013', a='0.023', sa='0.020'),
    'invitation':dict(x='0.087', low='0.090', b='0.009', sb='0.004',
                      i='-0.016', si='0.009', a='-0.001', sa='0.016')
}
FAMILY = [(o,k) for o in CELL for k in ('b','i','a')]
Z = D(str(NormalDist().inv_cdf(1-0.05/(2*len(FAMILY)))))
ZERO, ONE = D(0), D(1)


def interval(s):
    x = D(s)
    d = D('0.5').scaleb(x.as_tuple().exponent)
    return x-d, x+d


def rectangle(o, k, simultaneous):
    r = CELL[o]
    lo, hi = interval(r[k])
    # Expand by the upper end of each plausible printed SE.
    padding = Z*max(map(abs,interval(r['s'+k]))) if simultaneous else ZERO
    return lo-padding, hi+padding


def corners(o, simultaneous):
    # Project the joint rectangle, enumerating all 2^6 vertices explicitly.
    ranges = [rectangle(label,k,simultaneous) for label,k in FAMILY]
    for vals in itertools.product(*ranges):
        pt = dict(zip(FAMILY,vals))
        yield tuple(pt[o,k] for k in ('b','i','a'))


def contrast(b,i,a):
    # Subtract the composition change in the mean vacancy response.
    u = a - (3*(b+i)-b)/4
    v = u+i
    assert u == a-b/2-3*i/4 and v == a-b/2+i/4
    return u,v


def rates(x,b,i,a):
    # Compute the low and high vacancy means, then split each by own status.
    low = x + b/4
    high = low + a
    y = [x, x+b, high-3*(b+i)/4, high+(b+i)/4]
    assert (y[2]-y[0], y[3]-y[1]) == contrast(b,i,a)
    assert (y[0]*3+y[1])/4==low and (y[2]+y[3]*3)/4==high
    return y


def surface(y,d):
    # z=own certificate, m=number of other study certificates.
    # Data identify y(1,0), y(0,1), y(1,2), y(0,3).
    base = [y[1]-d, y[0], y[3]-d, y[2]]
    own = [p+d for p in base]
    assert min(base+own)>=0 and max(base+own)<=1
    assert [base[1],own[0],base[3],own[2]]==y
    return dict(additive_own_difference=d, z0_by_m=base, z1_by_m=own)


def hull(seq):
    return [[min(v),max(v)] for v in zip(*seq)]


def calculate(o):
    r = CELL[o]
    x,b,i,a = (D(r[key]) for key in ('x','b','i','a'))
    check = [xx+bb/4-ll for xx,bb,ll in itertools.product(
        interval(r['x']), interval(r['b']), interval(r['low']))]
    out = dict(printed=r, implied_low_mean=x+b/4, low_residual_bounds=[min(check),max(check)])
    if min(check)>0 or max(check)<0:
        return dict(out,stop='reference means incompatible after rounding')
    y = rates(x,b,i,a)
    assert all(ZERO<=p<=ONE for p in y)
    out['cells_low0_low1_high0_high1'] = y
    out['u_v'] = contrast(b,i,a)
    # Unconstrained outer rounding bounds. The printed B mean is a validation
    # target only. No SE for x is included in the six-coefficient rectangle.
    out['cells_rounding'] = hull(rates(xx,*abc) for xx in interval(r['x'])
                                 for abc in corners(o,False))
    for key, simultaneous in [('rounding_u_v',False),('bonferroni_u_v',True)]:
        out[key]=hull(contrast(*abc) for abc in corners(o,simultaneous))
    out['clear_nonholder_penalty'] = out['bonferroni_u_v'][0][1]<0
    # Bounds on a common d from 0 <= unobserved y(z,m) <= 1 at each m.
    lo = max(y[1]-1,-y[0],y[3]-1,-y[2])
    hi = min(y[1],1-y[0],y[3],1-y[2])
    out['feasible_constant_own_difference']=[lo,hi]
    for d in (lo,hi):
        surface(y,d)
    out['constructed_marginal_examples']=[surface(y,d) for d in (ZERO,hi/2) if lo<=d<=hi]
    return out


def main():
    cli=argparse.ArgumentParser(description=__doc__)
    cli.add_argument('paper',type=Path,nargs='?')
    args=cli.parse_args()
    if args.paper and hashlib.sha256(args.paper.read_bytes()).hexdigest()!=PDF_SHA:
        raise ValueError('Paper version differs from frozen PDF')
    output=dict(critical_value=Z, m_order=[0,1,2,3], per_outcome={o:calculate(o) for o in CELL})
    print(json.dumps(output,default=str,indent=2,ensure_ascii=False))


if __name__ == '__main__':
    main()
