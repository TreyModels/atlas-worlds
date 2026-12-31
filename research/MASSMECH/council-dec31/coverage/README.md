# How much of the upper-secondary rebound depends on the sample?

In the 17 systems with a verified January population calendar, pupils increased by 10.43 log points in the three years after a pause. Across all 98 systems with a pause, the increase was 5.89. Most of the difference appeared as soon as we required complete records for the birth study. Among systems with equally complete records, the gross enrolment ratio rose by 4.42 percentage points with a verified January calendar and 4.38 without one.

| Upper-secondary observations | Systems | Pauses | Pupils, log points | Age group, log points | Gross ratio, log points | Gross ratio, pp |
|---|---:|---:|---:|---:|---:|---:|
| All | 98 | 197 | +5.89 | −0.12 | +6.01 | +3.51 |
| 2006–16 | 71 | 123 | +6.07 | −0.97 | +7.05 | +3.88 |
| Complete records with stable ages | 44 | 74 | +9.60 | +1.11 | +8.49 | +4.40 |
| January verified | 17 | 30 | +10.43 | +1.96 | +8.48 | +4.42 |
| Other eligible systems | 27 | 44 | +9.08 | +0.57 | +8.50 | +4.38 |
| All with unflagged dates | 44 | 92 | +7.83 | +0.84 | +6.99 | +4.13 |

The 30 dates agree exactly with birth-flows/annual.csv. A separate forecast used 207 windows in 34 systems, including dates without a pause. The 197 pauses include 122 followed by more pupils. The decomposition in matrix-dec31 uses 94 of these 122 with aligned completion estimates. Here we retain declines and count each country once per row. The 28 systems with verified January ages contribute 62 pauses if the date and completeness requirements are removed.

The verified group began with lower gross ratios (56.1% versus 68.0%) and faster earlier growth in pupils (26.88 versus 17.42 log points). Its subsequent growth exceeded that of other eligible systems by 1.36 log points (95% interval −8.89 to +11.60). The adjusted gap was +0.03 (−8.71 to +8.77) on 70 pauses in 42 systems. The adjusted log ratio gap was −2.71 (−11.95 to +6.53). None of the twelve coverage comparisons survived Holm adjustment. The intervals allow sizeable differences.

## What the broader sample shows

The gross ratio rose by 3.64 points in 104 pauses with flat or shrinking age groups and by 3.43 points in 93 with growing age groups. The corresponding changes in pupils were −1.45 and +12.07 log points. Counts rose in 41 of the first 104 and 81 of the other 93. The two groups have different starting conditions and can include the same country in different years.

At upper secondary, gross ratios below 50% at the end of the pause were followed by +18.10 log points in pupils, compared with +5.93 at 50–79% and −0.52 at 80% or more. In percentage points the corresponding ratio increases were +3.40, +5.58 and +1.91. Low-income systems averaged +20.47 log points in pupils, of which 9.02 came from growth in the age group. The lower-middle, upper-middle and high-income means were +14.32, +2.48 and −0.74. The income file covers 190 pauses in 94 systems. Starting lower-secondary completion below 50% also coincided with larger increases in pupils (+19.45 versus +1.12 above or at 80%). The corresponding gross ratio changes were close (+3.49 versus +3.11 points).

The full set of primary pauses was followed by +1.40 log points in pupils and −1.87 points in the gross ratio. At lower secondary the changes were +0.91 and +0.18. Most of these earlier-stage pauses began at ratios of 80% or higher. Within that range the gross ratio changed by −2.06 points at primary, −0.27 at lower secondary and +1.91 at upper secondary. Gross ratios count pupils of all ages.

## Influence and source checks

Mozambique accounts for much of the difference between the verified and broader samples. Between 2012 and 2015, the count rose from 132,324 to 268,415, with 82,577 of the 136,091 additional pupils appearing in 2013 alone. The February 2026 UIS release names the same survey source throughout and gives no qualifier for the count. The private and public shares from 2013 onward carry the UIS_EST qualifier. We cannot establish from these records whether the increase reflects new pupils or changed coverage. Without Mozambique, verified growth falls to +6.66 log points and the gross ratio still rises by 4.04 percentage points.

Seven of the 197 pauses include a one-year rise or fall in pupils of more than 25% in multiplicative terms. The review uses absolute log changes above log(1.25). Azerbaijan switches from a mined statistical yearbook to the UIS survey between 2017 and 2018, when pupils increased from 184,435 to 321,759. Malta has a missing intermediate year. The seven cases are retained in the main results. Excluding them leaves 190 pauses in 93 systems and +3.95 log points in pupils, +2.82 points in the gross ratio. The verified and other complete-record groups then average +6.66 and +5.48 log points respectively.

The January birth sum declined by 0.26 log points in the verified group while the observed school-age population rose by 1.96. Lebanon in 2012–15 accounts for over half that difference. Its age group increased 20.85 log points while the corresponding birth sum increased 0.66. Omitting Lebanon brings the two averages to +0.78 and −0.32. A verified age calendar establishes which ages were counted. Differences between births and residents can also reflect migration, mortality or revisions.

## Completion and ownership

On 86 pauses with reported upper-secondary completion at both endpoints, the reported change was +2.27 percentage points, the modelled change +2.13 and the gross ratio change +2.54 (42 systems). Shifting the completion comparison four years forward gives +1.97 reported and +1.81 modelled, with +1.39 for the original gross ratio on those 54 pauses in 33 systems. Only four verified systems supply reported pairs at either lag. The surveys describe different age groups and do not link pupils to their eventual graduation.

With private shares at both dates, pupils per hundred members of the initial age group rose by 1.90 in 157 pauses across 80 systems. Private institutions accounted for 0.80 and other institutions for 1.11, allowing for rounding. In 11 verified systems the comparable figures were 0.30 and 5.26. Removing Mozambique leaves 0.23 and 4.62 in ten systems. The institution calculation uses the complement of the private share and measures enrolment rather than who paid.

## Reproduction

Run from research/MASSMECH with a Python environment containing pandas, NumPy, SciPy and statsmodels.

    python council-dec31/coverage/coverage.py
    python council-dec31/coverage/audit.py ~/overnight-research-local/astra-inputs/OPRI-202602.zip

PLAN.md records the initial design. cases.csv gives individual windows. summary.csv gives country-balanced group averages. gaps.csv gives cluster intervals and Holm adjustments. influence.csv gives leave-one-country-out results. The audit checks the source archive against trajectories/data/UPSTREAM.sha256 and extracts the four upper-secondary indicators and accompanying metadata for the seven large annual changes. The 25% review threshold and the Lebanon sensitivity were selected after examining the records.
