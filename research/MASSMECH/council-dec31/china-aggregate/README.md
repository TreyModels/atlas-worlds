# Can the contract gap be explained by rural and urban composition?

The published [2022 contract table](../china-jobs/contracts_china_2022.csv) compares currently employed people aged 25–54 in the three paid-work categories with valid contract answers. Upper-secondary workers had a signed contract more often than junior-secondary workers in both places. The gap was 25.90 percentage points in rural areas and 18.61 in urban areas. The two other adjacent gaps were smaller in each place.

The new calculation holds those four group rates fixed within each place and varies the mixture of rural and urban workers. The upper-secondary difference is the largest adjacent gap under every common mixture, including a 50:50 mix, which gives 22.26 points. Even assigning every upper-secondary worker the lower rural rate of 69.66% and every junior-secondary worker the higher urban rate of 53.61% leaves 16.05 points. The bounds use convex combinations of the published rates. They are not confidence intervals. Standardizing residence alone cannot explain the difference.

The [original occupation-adjusted comparison](../china-jobs/contract_gaps_china_2022.csv) was 16.73 points, with a 95% interval from 11.68 to 21.79. That adjustment and the residence check are different calculations. The comparison applies to contract status among people already working and cannot identify the chance of getting a job or being hired on the strength of a credential.

Run `python3 residence.py` to reproduce the [table](residence.csv). The input is the published aggregate table only.
