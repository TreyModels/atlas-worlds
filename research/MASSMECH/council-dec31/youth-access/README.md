# High-skilled work at ages 25–29 after secondary school

There is no observed training label for the share of 25–29-year-olds with secondary schooling who hold high-skilled jobs in the ILO extracts available here. The three pairs of variables are observed separately. Those tables are sufficient to show how much freedom remains in the missing cells.

## What we can see

In the [matched labour surveys](bounds.csv), the share of young adults with tertiary education and the share of employed young adults holding high-skilled jobs are both observed. So is employment among people with intermediate education. This category includes upper-secondary and post-secondary non-tertiary qualifications. It does not distinguish people who stopped at upper secondary. High-skilled work means an occupation at ILO skill level 3 or 4, including managers, professionals and technicians.

I matched 1,534 country-years across 133 countries, using the same year and survey source. The [five-year changes](windows.csv) cover 942 intervals. Tertiary attainment at ages 25–29 rose in 797 of them across 87 countries. Averaging within countries first, the tertiary share rose by 5.01 points, the high-skilled share of jobs at those ages by 2.15 and the employment rate for people with intermediate education by 0.76. The availability of skilled jobs and employment of secondary graduates can both rise even if the fraction of those secondary graduates holding skilled jobs falls.

The [within-country test](direction.csv) uses the change in the tertiary share of people aged 25–29. For a ten-point increase over five years, the high-skilled share among all workers of that age rose by 3.20 points [1.71, 4.69]. The employment rate for intermediate education rose by 0.62 points [−0.64, +1.87]. These are associations in 72 countries after adjusting for starting levels, growth of GDP per person, country and year. The first survives correction for multiple testing. The second does not.

## Can we recover the missing cell?

I used the age totals at 20–24, 25–29 and all other ages, with intermediate, advanced and all other education groups. The nine cells record the possible counts of high-skilled workers. Each has a lower bound of zero and an upper bound equal to the number employed in that cell. Row sums must match the occupation counts by age, and column sums must match the occupation counts by education. I minimized and maximized the cell for 25–29-year-olds with intermediate education. The exercise includes the rest of the working population to enforce the published national totals.

In **none** of the 797 periods of rising tertiary attainment do the data force a gain or a loss for this group. The average feasible change in its high-skilled share ranges from −68.58 to +70.98 points among workers and −48.53 to +50.84 among all people with intermediate education. These are accounting bounds. They describe possible arrangements of the observed counts. These limits are much wider than conventional confidence intervals. No observation in these files establishes how jobs were allocated across age and education simultaneously.

The bounds also allow either sign for the regression slope. I combined the weights of a survey year wherever the same observation appeared in more than one interval, then selected the lowest or highest feasible allocation for each observation. The slope per ten-point change can exceed 100 points because it scales up a much smaller typical change. The relevant implication is the lack of a determined sign.

## What about workers of all ages?

The [direct occupational tables](secondary.csv) give the high-skilled share among employed people with upper secondary alone. Over five years this share fell by an average of 3.06 points in the sample of 17 countries where I could match it to tertiary attainment among 25–29-year-olds. The association with a ten-point rise in that attainment was +0.02 [−5.73, +5.77]. The larger intermediate group gives −1.03 [−2.28, +0.23] in 84 countries. The decline in the average does not establish displacement by graduates.

The education-specific occupation data for China do not provide a comparable recent series. The 2000 survey is the only matched observation in the international files. The [Chinese recruitment data](../china-degrees/README.md) document a contraction in eligibility for junior-college qualifications in a specific public sector. They cannot establish a nationwide occupational change for people stopping at secondary.

## What a neural network can learn

The [MASSMECH network](../neural/README.md) forecasts the share of high-skilled work at ages 25–29 across all qualifications and among intermediate or upper-secondary workers across all ages. It learns from actual country-year changes. There is no observed outcome for the joint cell. Training on guessed allocations would carry the assumptions of the allocation into the predictions. I kept the two measured outcomes separate.

Run `python3 margins.py`, `python3 direction.py` and `python3 secondary.py` using NumPy, pandas and SciPy. The [plan](PLAN.md) describes the comparisons. The scripts use the [education counts](../youth-level/observed.csv.gz), [population counts](../youth-graduates/attainment.csv.gz), [occupation by age](../youth-entry/age_occupation.csv.gz), [occupation by education](../youth-entry/occupation_counts.csv.gz) and the [national panel](../neural/panel.csv.gz). The inputs are aggregate surveys. The intervals for regression coefficients use country clustering. The displayed bound limits are mathematical limits on the missing joint cells. No country-level comparison identifies an employer's decision to exclude an applicant.
