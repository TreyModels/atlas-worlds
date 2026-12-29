# When a donor offers money for a reform already under way

Suppose a ministry has drafted an extra year of compulsory schooling. A donor reads the draft and offers to pay if the country adopts it. The offer precedes the law. Did the money change the decision?

I simulated a case in which the draft alone raises the chance of adoption from 15% to 45%. Every ministry with a draft receives an offer. No other ministry receives one. The decision rule ignores the offer. I then asked an analyst to identify which rule produced the decisions of 160 ministries. The analyst could see the public and private conditions of the decision and knew the size of the response. A decisive choice required the observed decisions to be at least ten times as likely under the leading rule as under the runner-up.

| What the analyst could consider | How donors selected ministries | Decisively credited the offer | Decisively identified the draft |
|---|---|---:|---:|
| Six rules, draft omitted | Every ministry with a draft | 76.71% | Unavailable |
| Seven rules including the draft | Every ministry with a draft | 0% | 0% |
| Six rules, draft omitted | Offers assigned independently | 0.13% | Unavailable |
| Seven rules including the draft | Offers assigned independently | 0.01% | 93.94% |

When the draft and the offer always coincide, they imply exactly the same probabilities. Including both makes their tie visible. Varying offers separately helps only if the analyst considers a domestic draft. With independent offers and the draft omitted, 69.51% of panels still produced a decisive error, usually in favour of some other rule.

## Could public comparison matter?

A second experiment holds information about the peer constant. What changes is whether the peer's lead becomes public. The other possibilities are professional advice, a funding offer, demand for places, no response and a mixed response to ranking and funding. With 40 ministries, a 30-point response to publicity and independently varied conditions, the public comparison rule received 70.33% of first-place credit when the analyst saw all four conditions. It won decisively in just 16.38% of panels. Where all conditions moved together, the four pure rules and the mixture gave identical predictions even with complete records.

This is a test of the design. These numbers describe simulated choices. I surveyed no government officials. [Meyer and colleagues](https://www.jstor.org/stable/10.1086/231174) discuss several processes, including the spread of professional models and the separation of formal commitments from practice. Public ranking represents one narrower proposal. Families might also react to publicity. A further test would vary whether foreign ministries or domestic families see the comparison.

## Replication and limitations

The [plan](PLAN.md) was recorded on Atlas Bridge as c43ed917-5f9c-4ff0-a151-b8e5baadcb8d before simulation. Run `python3 -B simulate.py` with NumPy 1.24.3 and pandas 2.3.3. See [full results](recovery.csv), [all choices](confusion.csv) and [paired gains](paired.csv). Each setting has 10,000 independent synthetic panels and shares draws across comparisons within a setting. The first result has a Monte Carlo standard error of 0.42 percentage point. The 93.94% rate has a binomial Monte Carlo standard error of about 0.24 point. These quantify simulation precision only. First-place credit splits ties equally. A missing true rule necessarily gets zero credit. The detailed scores report the fraction of decisive errors separately from the fraction attributed to the donor.

The design uses one decision per ministry. The analyst knows the true response magnitude and cue distribution. The model deliberately holds the probabilities of hiring and pupil growth conditional on adoption and staff fixed across rules. Those terms cancel when comparing the likelihoods. The public-record calculation integrates out unreported conditions. Independent offers change the experiment itself. The model supplies no estimate of how often governments follow these rules. It tests neither a complete sociology of education nor the costs of implementing a mandate.
