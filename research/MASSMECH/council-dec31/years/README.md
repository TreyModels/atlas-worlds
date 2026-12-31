# Does a rise in lower-secondary-age attendance amount to spending more time repeating grades?

The local cross-country files contain no pupil-level records linking age to grades completed. The attainment extract covers age 20–24 in 2005 and 2020. The WIDE years-of-schooling measure also covers young adults. I therefore used the reported count of repeaters as a direct test and reconstructed grade histories where the figures permit it.

The clearest result is that **more recorded repeaters account for very little of the growth**. In 67 three-year windows across 32 countries, participation among lower-secondary-age children rose by at least three percentage points while their population changed by at most 3%. Per hundred children of the initial age group, 8.48 more were enrolled somewhere. The lower-secondary roll grew by 5.90 pupils. Its observed general-programme repeater count fell by 0.02 and the remaining roll grew by 5.92.

| November 2026 UIS comparison | Countries | Windows | Added pupils anywhere | Added lower-secondary pupils | Added repeaters | Added other pupils |
|---|---:|---:|---:|---:|---:|---:|
| Age population within ±3% | 32 | 67 | +8.48 | +5.90 | −0.02 | +5.92 |
| Age population within ±1% | 15 | 29 | +9.52 | +6.11 | +0.18 | +5.93 |
| Unflagged observations, ±3% | 16 | 26 | +8.58 | +4.65 | −0.40 | +5.05 |
| General programmes match full roll, ±3% | 11 | 23 | +11.19 | +6.19 | −0.34 | +6.52 |
| Exclude gains above 20 points, ±3% | 30 | 63 | +6.46 | +5.20 | −0.17 | +5.38 |

Means are per hundred initially school-aged children, with equal country weights. On the 67 windows, the country-level 95% interval for the change in recorded repeaters is −0.49 to +0.44 pupils. Of 59 windows where the roll rose, none had a majority of the gain in recorded repeaters. The largest such share was 44% in Nepal in 2024. The number outside the recorded repeater category rose in 61 of 67 windows. The result also holds on the 54 windows common to February and November, where recorded repeaters fell by 0.25 in both and the remaining roll rose by 5.62 and 5.75 respectively.

The age-group count subtracts reported children outside education from the school-age population. The independent roll counts pupils of any age at lower secondary. These two groups overlap, but the difference between their gains cannot identify which pupils were still in primary or already in upper secondary. The repeater series covers general programmes. The remaining roll includes pupils in other programmes, including any repeaters outside the reported category. In the matched-general check, the independently inferred general enrolment count agrees with the total to within 0.1% throughout each interval. The accounting also leaves open delayed entry and longer schooling without repeating a grade.

## What happened at the next age?

For a lower-secondary level lasting d years, children at the entry age at t would normally reach the first upper-secondary age at t+d. I compare the upper-secondary roll then with the roll three years before it. The two official age ranges must be contiguous, and their entry ages and durations stable over each comparison. The counts cover pupils of all ages at that level. They cannot establish the destination of particular children.

On 46 supported gain windows in 22 countries, the later upper-secondary roll rose in 43. The country-balanced frequency was 90.91%, compared with 49.93% after 143 windows of nearly flat lower-age participation across 44 countries. The latter group had participation changes within one point either way. The later upper roll increased by 6.96 log points against a 1.27 log-point increase in its age group. Where the upper age group also stayed within 3% of its initial size, the roll grew in 35 of 37 windows. On 42 gain windows with comparable upper net rates, participation anywhere rose by 3.29 percentage points.

Growth was already underway. Among 17 countries with complete timing information, the upper roll grew 7.92 log points in the three years before the lower-age gains, 11.57 during the gains, 6.59 in the interval ending at the next nominal stage and 4.53 over t to t+3. The last comparison starts when the lower-age gain ends and can overlap the interval ending at t+d. The first-to-next-stage interval can overlap the original interval when d is under three years. The timing check requires all four comparisons.

After allowing for date, initial lower participation, current upper gross ratio, prior upper growth in both periods and growth in the later upper-age group, the frequency difference was +9 points [−22, +40]. The corresponding change in log pupil counts was +1.87 [−2.86, +6.60]. A direct match to other countries within four calendar years, ten points of initial lower participation, fifteen points of upper gross enrolment, five log points of later age growth and ten log points of each earlier upper growth rate leaves 15 pairs in 11 countries. The later growth difference was +0.11 log points. This smaller comparison has limited support. None of the four main conditional tests for later upper counts, gross ratio, net participation and reported lower completion survived Holm adjustment.

## Did more pupils reach the final grade?

The UIS repetition rate for a grade at t uses the number who repeat that grade in t+1. I recovered the approximate grade count by dividing next year's repeater count by this year's rate as a proportion. The reconstructed roll must sum to the independently reported lower roll within 0.1%. All reported grade repeaters must sum to the reported total. In November 524 annual observations across 93 systems meet these checks.

I followed first-grade pupils outside the recorded repeater count at t to the final-grade count outside that category at t+d−1. I compared the same dates three years earlier. The grade estimates use next year's return and are retrospective. The fixed-progression benchmark multiplies the newer first-grade number by the earlier final-to-first ratio. It does not distinguish transfers, late returners or changes in reporting.

Only five of the 67 low-growth windows have a complete three-year trace. Four are in Venezuela and one in the Dominican Republic. All five show growth at the final grade. Across the two systems the final-grade increase was 1.83 per hundred initially school-aged, compared with 1.18 expected from the earlier ratio. Relaxing the population restriction gives 19 gains in ten countries, with a final-grade increase of 2.00 compared with 2.26 expected. The one-year comparison gives 12 low-growth gains in eight countries, with 0.94 more final-grade pupils against 1.31 expected. The small samples limit generalization. Final-grade enrolment is not a completion certificate.

The separate reported completion comparison uses the midpoint of the three-to-five-year survey age lag. Completion at t+4 minus t+1 is associated with age-group participation at t minus t−3. On 35 supported gain windows in 14 systems completion rose 2.80 points, compared with 0.70 across 90 nearly flat windows in 24 systems. After allowing for date, initial participation and earlier net gains, the difference on common support was −1.13 [−3.22, +0.97]. The modelled comparison was +0.92 [−0.01, +1.85]. The last-grade trace tests movement through the programme more directly, but covers far fewer countries.

## Reproduction

Run from research/MASSMECH with pandas, NumPy, SciPy and statsmodels. The scripts use the original February and November OPRI archives, the adjacent joint and completion directories and the original grade timing audit in cohorts.

    python council-dec31/years/data.py
    python council-dec31/years/years.py
    python council-dec31/years/summary.py
    python council-dec31/years/check.py

PLAN.md records the initial design. The direct counts, grade reconstruction and indicators are in annual.csv.gz. The country-period records are in windows.csv.gz. Summary tables are in summary.csv, effects.csv and matches.csv. The extreme-change, matched-country and earlier-growth tests were added after examining coverage. The results are aggregate comparisons and cannot measure individual years of schooling.
