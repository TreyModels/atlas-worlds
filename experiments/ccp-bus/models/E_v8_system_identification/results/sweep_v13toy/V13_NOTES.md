# v13 toy: trust collapse and CCDI limits (owner mechanism, 8 Dec 2026). Synthetic; calibration only.

First version (results/sweep_v13_inert): distrust stayed at zero in most settings, so it did not test the idea.
Fix (made once, after seeing that): distrust accumulates from each discovery exceeding expectation; the starting
expectation range lowered to 1-6% (good faith). Distrust now exceeds 1 in 49% of sampled settings.

- Senior growth >= 3 (target 4.0): bus_trust 4% of runs, capacity 4%. Growth >= 2: 15%. No dated inputs in bus_trust.
- How much CCDI knows and its manpower limit barely move the senior surge (PRCC -0.04 and 0.00). Knowledge does move
  months-in-post (-0.32) and the post-2012 ratio (+0.21).
- Five comparable statistics: capacity 0.65, bus_trust 0.15, bus_delivery 0.09, mao 0.04. Misfit percentile 0.97.
  ABC self-test 0.40; bus_trust recovered only 10/46.
- The loop can generate escalation but does not fix its timing; a surge landing in 2023-25 is chance under it.
