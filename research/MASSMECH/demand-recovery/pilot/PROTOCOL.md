# Could an observer recover what started an expansion and what sustained it?

## Local pilot plan, 29 December 2026

Suppose families sought more schooling first and the state paid to keep the expansion going. Would the international series look much different if the order were reversed? Give each synthetic world an initial impetus and a later one. Cross the seven alternatives in both periods, including the seven cases where the impetus stays the same. The target is the assigned process for a whole panel at one level, never the motives of a particular country. These are simulated expansions in existing systems. Neither date purports to be the historical start of mass schooling.

Use the 187 systems with positive real PPP income per person throughout 1998–2024 in the MASSMECH aggregate archive (f272e29f). Hold their income changes and regions fixed. Give primary, upper secondary and tertiary different starting enrolments. At each level retain only the annual changes the archive could show in gross enrolment, private share, real government spending per resident and relative monthly earnings. Require matching pay sources and notes at both dates. No interpolation. Use available pairs for each comparison. Actual schooling, spending and pay values have no role in fitting or testing the classifier. This plan follows inspection of the files, coverage and earlier research. There is no independent empirical validation in this exercise.

## Make the histories

In 1999–2011 give each system a four-year impulse beginning in one of the first four years. In 2012–24 apply the later process each year. Carry forward earlier conditions. The observer knows the split. With matched shocks, switch off the first impulse to check its effect on 2011 enrolment and the later one to check its effect on 2024 enrolment. Keep flat and declining systems.

Start gross ratios in the ranges .62–.98, .25–.78 and .06–.42 respectively. Permit spare places or unmet demand. Realised attendance in the model is the smaller of demand and places. Families value earnings from skills, rank as qualified workers become more numerous and eligibility for jobs that require a qualification. Firms value productivity and cheaper screening. State investment stands for expected fiscal, administrative and strategic gains subject to resource limits. No separate identification of these motives is attempted. All alternatives allow demand to induce investment, public provision to reduce costs and qualified entrants to affect hiring. Allow common income, regional and local shocks, persistence, spending unrelated to seats, transfers between sectors and noisy pay. Give the same distribution of impulse sizes to each alternative, with strength uniform from 0.7 to 1.3 across worlds before channel allocation.

1. Families increase willingness or ability to pay.
2. States fund places and reduce the cost to families.
3. Employers want more productive workers. Their pay response can precede enrolment.
4. Employers tighten eligibility as the pool qualified to apply grows, without a necessary pay increase.
5. Institutions spread through regional imitation, with shared timing and a response to earlier expansion elsewhere in the region.
6. A common improvement associated with income growth affects families, firms and states together.
7. An initial push divided across the three actors strengthens feedback from qualified labour to hiring requirements and from demand to provision.

The equations and nuisance parameters will be fixed in code before scoring. The magnitudes are illustrative. No search for good separation. In a harder test keep 25% of each distinctive intervention and blend in 75% of the equal mixture of all seven. Reuse each world's innovations. Apply the original decision rule without retraining.

## What the observer can use

For each period and level separately pool country-year changes. Use only Pearson correlations of changes at the same date and a one-year lag in both orders, including own lags. Add the lagged change in mean peer enrolment, excluding the focal system. Use no levels, means, variances, identifiers, coverage counts, timing of interventions or internal decisions as predictors. Verify invariance to positive affine changes of units. Compare enrolment alone (including peers), all five series with historical gaps, and complete synthetic reporting. Check an independent permutation of test labels against the one-in-seven chance rate.

Use linear discriminant analysis with equal priors and 20% shrinkage of the pooled covariance towards the identity after standardising with training data. Draw independent worlds for all 49 ordered pairs, 24 per pair for training and 64 per pair for testing. Use NumPy PCG64 with root seed 20261229 and separate streams for training, testing and permutation. No test-world reuse for tuning. Report confusion matrices, accuracy, recall and precision, and the share getting both periods right. Estimate Monte Carlo standard errors conditional on training by summing variance contributions within each ordered pair across independent test worlds. Pair method contrasts within world. The worst-case overall accuracy error is about 0.9 percentage points, larger for subgroups. Record counts, software, failures and deviations.

For a useful seven-way distinction require at least 70% accuracy and at least 50% recall for every alternative in both periods at each level, including the harder test. These are pilot decision rules. Report individual confusions even if the average clears the bar. Even a pass would require new evidence on how the proxies relate to decisions before drawing historical conclusions.
