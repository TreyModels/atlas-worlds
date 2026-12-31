# Do participation gains predict completion at the same level?

For upper secondary, the two often rise together. A five-point increase in participation anywhere among young people of upper-secondary age was associated with a 2.18-point increase in subsequent reported completion. Yet the estimate was sensitive to which histories were available, and adding the participation gain made the held-out forecast slightly worse. The evidence is weaker at lower secondary.

The outcome is the share of a cohort that had finished the level by the time of the survey. These data cannot tell us the number of qualifications awarded in a year.

## Matching the ages

The [UIS completion definition](https://www.uis.unesco.org/sites/default/files/medias/fichiers/2025/09/sdg4-data-digest-2019-en_0.pdf?hub=183#page=46) covers people three to five years older than the official age for the last grade. Let the intended age in that grade be entry age plus duration minus one. In survey year s, the three birth years are s minus that age minus three, four and five. For each cohort I averaged the participation rate over its nominal years at the level, then averaged across the three cohorts. With a three-year course that gives weights 1, 2, 3, 2, 1 over years s−7 through s−3. The age-specific enrolment rate describes all the young people of those ages. It does not track these individuals through their grades.

The intended completion observation ages in this sample span 16–21 for lower secondary and 19–24 for upper secondary. I required stable entry ages and durations during each exposure window and the same definitions at both endpoints. The opportunity for participation in the school register precedes the completion survey, although for three-year intervals the last exposure coincides with the baseline survey year. Only 18 upper-secondary and seven lower-secondary survey pairs have wholly separate exposure windows.

The earlier progression-dec30 analysis followed gains in completion into the *next* level and used a four-year shift for survey timing. Here the outcome is completion at the *same* level and the exposure covers every nominal year of schooling. The four-year shift is retained as a sensitivity. In both analyses the annual modelled series is retrospective. UIS describes how older cohorts in a later household survey can inform earlier estimates. [UIS estimation method](https://www.uis.unesco.org/sites/default/files/medias/fichiers/2025/08/TCG5-REF-7-completion-rate.pdf#page=4)

## Results on survey dates

Each starting survey is paired with the earliest survey three to six years later. The two participation measures are total net enrolment anywhere and the gross ratio at the level. The latter includes pupils outside the official age range. I estimated the change in completion per five-point increase in each measure separately, adjusting for starting completion, both initial enrolment rates, date and survey spacing. Countries receive equal weight. The intervals are country clustered.

| Source and stage | Countries | Pairs | Net anywhere, pp | Gross at level, pp |
|---|---:|---:|---:|---:|
| Reported, lower | 53 | 346 | +0.09 [−1.03, 1.20] | +0.37 [−0.35, 1.09] |
| Reported, upper | 59 | 409 | +2.18 [0.58, 3.79] | +0.49 [−0.06, 1.04] |
| Modelled on reported dates, lower | 52 | 341 | +1.24 [−0.05, 2.53] | +0.56 [−0.28, 1.39] |
| Modelled on reported dates, upper | 56 | 403 | +1.10 [0.23, 1.97] | +0.22 [−0.03, 0.47] |
| All modelled dates, lower | 82 | 648 | +0.36 [−0.43, 1.14] | +0.81 [−0.01, 1.62] |
| All modelled dates, upper | 88 | 710 | +1.22 [0.64, 1.80] | +0.33 [0.04, 0.61] |

Only the upper net estimate survives Holm adjustment across the four main reported comparisons (p=.034). Including both changes together gives +1.95 points for upper net participation [0.17, 3.73]. Among 48 upper-secondary pairs with a net gain of at least five points, 44 show higher completion. The average completion change was positive in all 20 countries represented. At lower secondary, 13 of 18 pairs showed an increase. The corresponding adjusted upper comparison of gains of at least five points against smaller gains was +2.69 points [0.76, 4.62].

On 284 pairs where both levels use the same documented survey sources on both dates, a five-point larger participation gain at upper than at lower secondary coincided with a 1.25-point wider change in completion [0.17, 2.33]. The corresponding gross comparison was +0.11 [−0.19, 0.40]. These paired changes account for common survey timing.

## Coverage and identification limits

There were 1,247 potential upper-secondary survey pairs in 149 countries. Requiring both gross and net histories leaves 409 pairs in 59 countries. The gross series alone supports more countries, and gives an estimated +0.56 points [0.19, 0.94] in 93 countries. A direct comparison of the two measures requires identical dates.

The February panel supplies 381 upper pairs in 57 countries, with a net estimate of +1.27 [−1.12, 3.65]. On the 367 pairs admitted in both releases, the estimates are +0.98 [−1.59, 3.54] in February and +0.87 [−1.81, 3.54] in November. The additional 42 November pairs matter more than revisions on the common dates. Using only the midpoint s−4 gives +1.54 [0.54, 2.53] on the same 409 November pairs, but +0.69 [0.05, 1.33] with the broader 607-pair midpoint coverage.

The November estimate is +2.00 [0.39, 3.60] on 170 intervals that do not overlap in survey time, +2.24 [0.49, 4.00] requiring stable age bands through the survey itself, and +1.97 [−0.38, 4.33] when both surveys share a programme family. On 384 pairs with an earlier survey, a five-point participation gain coincided with +2.19 points of completion growth in the target interval and +2.27 points in the preceding interval, each with its own completion baseline. The participation contrast overlaps parts of the earlier school history. This check indicates that the association could reflect an established trend.

## Forecasting

The forecast benchmark uses initial completion, starting net and gross enrolment, date and spacing. I held out each test country and used only training outcomes dated by the final exposure year. The date condition gives a historical test using today's data vintages, since the release dates of earlier surveys are unavailable. On 327 upper-secondary survey pairs in 57 countries, adding net changes moved root mean squared error from 5.70 to 5.84 points, raising mean squared error by 4.80%. Adding gross changes raised it by 11.52%. The network of survey observations was too thin to show a reliable predictive gain.

The retrospective modelled series behaves differently. Across 629 upper-secondary pairs in 84 countries, adding net changes reduced mean squared error by 19.56%. This is consistent with a smoother outcome, and the modelled data may use later surveys. It cannot validate an advance forecast of reported completion.

## Independent surveys

WIDE April 2026 includes 244 upper-secondary pairs with both school measures, but 210 reproduce UIS completion changes within 0.1 points. The [WIDE data note](https://www.datocms-assets.com/41369/1611507907-about-wide.pdf) gives matching definitions. Only eight same-programme DHS/MICS pairs in six countries have complete upper-age exposure histories. The wider midpoint comparison has 18 such pairs in 13 countries with net participation.

A separate survey-only check uses three consecutive DHS or MICS dates, each three to five years apart. The first two provide the change in attendance anywhere, the last two the completion change. Eight countries have 13 upper-secondary triples with stable grade ages. The average attendance gain is 11.94 points and the later completion gain is 2.71. The directions agree 58% of the time after country weighting. A single Nepal MICS attendance increase of 83.82 points between 2010 and 2014 dominates the comparison. Only two triples also have the two register measures at both exposure dates. Survey attendance at the middle date and completion at the same date share a survey, and the spacing only approximately aligns cohorts. These data cannot establish an independent cross-country relationship.

## Reproduction

Run from research/MASSMECH using Python with pandas, NumPy, SciPy and statsmodels. The scripts use the adjacent joint directory, matrix-dec31/completion.csv and the two local archives named in data.py.

    python council-dec31/completion/data.py
    python council-dec31/completion/pairs.py
    python council-dec31/completion/estimate.py
    python council-dec31/completion/forecast.py
    python council-dec31/completion/survey_check.py
    python council-dec31/completion/sensitivity.py
    python council-dec31/completion/stage.py

PLAN.md records the initial design. The additional programme, earlier trend, paired-stage and survey-only checks are exploratory. The raw cohort dates are in exposures.csv.gz and pairs.csv.gz. Results appear in estimates.csv, gains.csv, forecast.csv, paired_stages.csv, sensitivity.csv and survey_triples_summary.csv.
