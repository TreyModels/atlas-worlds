# What could we learn about demand for schooling?

Exploratory calculations on the existing MASSMECH archive. These are coverage counts and arithmetic scenarios. No behavioural parameters have been fitted and no simulations have been run in this check.

## How many applicants would have to take up new offers?

For each 100 people who applied, let S be those who started and U those who got no offer. To increase starts by 10% with new entrants coming entirely from U, the number needed is 0.10 × S. Divide by U and express the result as a percentage. A result above 100% rules out that route on its own. A smaller figure leaves it open. The calculation holds current starts fixed, with no displacement, new applicants or changes among those who already received an offer. It leaves the eligibility and willingness of unsuccessful applicants unknown.

The file offer_thresholds.csv repeats the arithmetic for 5%, 10% and 20% more starts. Ten of sixteen systems could reach 10% more starts if a quarter of the people who received no offer could obtain and use a suitable one. At 10% take-up the count is three, at 50% it is thirteen. All percentages are scenarios. These are people per hundred applicants to first-degree programmes, covering different mixes of institutions and students. First-degree admissions are a poor proxy for parental preferences alone. See the [archived OECD coverage notes](https://github.com/TreyModels/atlas-worlds/tree/f272e29fb8b3570f8e9d7f95b3ab741008383990/research/overnight-research-2026-12-23/mass-schooling-figures/oecd-admissions). The Flemish row is dominated by health and welfare, and some systems have partial coverage. Removing the Flemish row leaves 9 of 15 at the quarter assumption.

## When could we see all three national series?

The national_coverage file requires a government spending amount, population, public and private rolls, and relative monthly pay by education. Within three-year windows the pay survey source must match. The same_notes rows also require the same ILO reporting notes at the two endpoints. Only endpoints are required. The windows overlap. The total is a coverage count, not the number of independent experiments.

The coverage and coverage_cases files ask how often these series are available at both dates in the paper 01 DHS and MICS samples. A lag of five or ten moves both target years earlier. A radius of two permits up to two years on either side, keeping distinct ordered dates. The last joint indicator requires all three national series at each of two common dates and the same pay source. Earlier dates provide a coverage sensitivity only. A survey on completion among young adults cannot date their actual schooling decisions. No imputation was used to count available observations. Published source estimates are retained.

At secondary level the public accounts cover lower and upper secondary together, the rolls and wealth surveys refer to upper secondary, and the ILO earnings ratio compares intermediate to basic education. Likewise the primary earnings contrast compares basic to less than basic and the tertiary contrast compares advanced to intermediate. The higher education survey measure is completion of at least two years. Availability on common dates does not make these populations or education levels identical. Public and private refer to institutional control. Government funding can pay for a privately run school.

## Replay

Run the following command with Python 3 and pandas from the directory containing this README in the research repository. The [source revision](https://github.com/TreyModels/atlas-worlds/tree/f272e29fb8b3570f8e9d7f95b3ab741008383990/research/MASSMECH) contains the detailed series definitions and source histories. The relative file names in the script also work there.

    python3 check.py ../..
