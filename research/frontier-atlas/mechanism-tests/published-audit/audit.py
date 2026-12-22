"""Independent audit of 2014 takeover rule; published-version transfer check.
No claim that the analyst's clipped completion is the published global game.
"""
import hashlib,json
from pathlib import Path
OUT=Path(__file__).resolve().parent
y,beta,theta=1500.,100.,1.
d=(y/(4*theta*beta**2))**(1/3)
left,right=(1-d)/2,(1+d)/2
m=y/(4*beta*theta*d)
eps=1e-7
threshold=m+beta*d*d
deviation=threshold+eps
candidate_payoff=y/2-theta*m*m
old_share=1. if deviation>threshold else None
old_payoff=y*old_share-theta*deviation*deviation
raw_share=.5+(deviation-m)/(2*beta*d)
clipped_share=min(right,max(left,raw_share))
clipped_payoff=y*clipped_share-theta*deviation*deviation
# All nonnegative expenditures for the analyst's capital-clipped linear border:
# on each tail the border is constant and costs strictly rise; within its linear
# segment the payoff is a concave quadratic with optimum at m.
stationary=y/(4*theta*beta*d)
assert abs(stationary-m)<1e-12
samples=[0.,m,threshold,deviation,threshold*2]
clipped_values=[y*min(right,max(left,.5+(z-m)/(2*beta*d)))-theta*z*z for z in samples]
assert old_payoff>candidate_payoff
assert clipped_payoff<candidate_payoff
assert max(clipped_values)<=candidate_payoff+1e-10
result=dict(parameters=dict(y=y,beta=beta,theta=theta,epsilon=eps),
 separation=d,left_capital=left,right_capital=right,
 candidate_spending=m,candidate_payoff=candidate_payoff,
 collapse_threshold_2014=threshold,deviation_spending=deviation,
 deviation_payoff_2014=old_payoff,deviation_gain_2014=old_payoff-candidate_payoff,
 raw_equality_border=raw_share,published_border_upper_bound=right,
 deviation_is_outside_published_border_domain=raw_share>right,
 analyst_capital_clipped_share=clipped_share,analyst_capital_clipped_payoff=clipped_payoff,
 interpretation='2014 counterexample reproduced; transfer to published game NOT established')
(OUT/'results.json').write_text(json.dumps(result,indent=2)+'\n')
print(json.dumps(result,indent=2))
