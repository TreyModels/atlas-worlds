# How much of the upper-secondary rebound shows up in attendance?

The February UIS release shows an average increase of 1.71 percentage points in school participation among upper-secondary-age young people over the three years after a pause. The count of young people outside school fell in 70 of 112 windows. The participation rate rose in 73. In eight windows the rate rose while the out-of-school count increased. Population growth can produce both changes together.

## Independent surveys

[WIDE's data note](https://www.datocms-assets.com/41369/1611507907-about-wide.pdf) defines the out-of-school proportion for young people of upper-secondary school age. I used its complement, without conditioning on which grade they attended. This is close to the target in the [UIS glossary](https://www.uis.unesco.org/sites/default/files/medias/fichiers/2026/05/UIS_Glossary_Education%20Metadata_0.pdf#page=161). The available WIDE file gives survey years without the interview month, school-year reference period or exact ages selected for each country. Matching dates therefore checks agreement at the level of annual labels. Survey attendance and administrative enrolment may differ even on the same date.

There are zero same-programme DHS or MICS pairs on the 112 pauses at t and t+3, including with either one-year shift. Other programmes supply 32 exact pairs in 14 countries. Eleven of those countries used the European Labour Force Survey and three used national surveys in Latin America. The country-balanced mean gain was 0.55 points in surveys and 0.65 in UIS, with a mean absolute gap of 2.44 points. The two series agreed in direction on 51% of windows after country weighting. Moving both survey dates one year earlier gives +1.06 points in 15 countries, and moving them one year later gives −0.03 in 14. Support changes across these matches.

The 14 matched countries started at 87% participation on average. Only two have observations below 80%, where the larger administrative increases occur. The survey comparison cannot establish the size of the gain in the low-participation systems.

Outside the pause sample, there are 22 DHS/MICS pairs in 18 countries with the same programme and stable UIS age bands three to six years apart. A single Nepal MICS record in 2025 reports 100% out of school among 419 respondents. With it included, survey attendance rose 1.12 points compared with 5.83 in UIS. Removing that pair yields +3.68 versus +5.76, with 83% agreement on direction and a mean absolute discrepancy of 5.99 points. This sensitivity checks measurement across dates and cannot identify a post-pause response.

## Direct counts and release revisions

I reconstructed participation using the published out-of-school count divided by the corresponding age population and subtracted the result from 100. This reproduces the net rate to the precision of the two published series. They share source data. In the original 112 windows the out-of-school count fell by 0.93 per hundred members of the initial age group. On the 48 unflagged windows it rose by 0.15 per hundred despite a 1.18-point rise in the rate.

The February and November 2026 UIS archives use the same indicator labels for enrolment and out-of-school counts. The November metadata combines enrolment and population source descriptions that appeared in separate fields in February. A text difference alone therefore does not identify a source change.

On 109 windows with complete endpoints in both releases, the mean net gain was +1.69 in February and +1.74 in November. Azerbaijan 2017 and Lebanon 2012 lose a net endpoint. Namibia 2013 loses the initial enrolment count. Hungary's official upper-secondary entrance age changes from 15 to 14 by the end of the 2017 and 2018 windows. El Salvador's duration changes from three to two years at both endpoints of the 2016 and 2018 windows. Removing those four windows leaves 105 in 55 countries with identical endpoint age definitions. The means are +1.77 and +1.75. The signs agree on 103 of 105 windows. The dates remain those selected in February throughout.

## Younger ages on the very same dates

On 94 pauses in 52 countries with comparable data for all three ages, the initial participation rates were 94.86% at primary age, 90.37% at lower-secondary age and 74.43% at upper-secondary age. The changes were −0.42, −0.75 and +1.54 points respectively. Lower initial participation left more room for increases. In the 15 windows where the two secondary rates began within five points, upper-age participation fell by 0.46 points and lower-age participation rose by 0.52. Those ten systems started near universal participation.

Pairwise tests allow either younger age group to be missing. The six Holm adjustments cover the post-pause difference, its change relative to the pause itself and the cumulative six-year difference for each younger age. Each country receives equal weight.

| Upper-age change less change at | Window | Systems | Pauses | Difference in points | 95% interval | Holm p |
|---|---|---:|---:|---:|---:|---:|
| Primary age | First three years | 55 | 101 | +2.00 | +0.79 to +3.21 | .010 |
| Lower-secondary age | First three years | 57 | 104 | +2.17 | +0.62 to +3.73 | .036 |
| Primary age | First three years less pause | 54 | 99 | +1.79 | +0.48 to +3.11 | .036 |
| Lower-secondary age | First three years less pause | 55 | 101 | +1.68 | −0.39 to +3.75 | .109 |
| Primary age | Six years | 46 | 80 | +2.60 | +0.59 to +4.62 | .038 |
| Lower-secondary age | Six years | 46 | 80 | +1.96 | +0.21 to +3.71 | .057 |

Of 91 upper-age windows with six-year follow-up, 56 showed an initial increase. In 39 of those 56 the rate was still above baseline at six years. In the 74 windows with all three age groups through six years, the upper-age mean increase of 1.40 points at three years became 1.32 at six. The six-year changes at primary and lower-secondary ages were −1.01 and −0.81. These are repeated age groups, with different children observed over time.

## Reproduction

Run from research/MASSMECH with pandas, NumPy, SciPy and statsmodels, alongside the original age-attendance folder and the three input archives specified in review.py.

    python council-dec31/age-review/review.py
    python council-dec31/age-review/sensitivity.py

The scripts check file hashes and country-year keys. PLAN.md records the design. The five-point comparison, exclusion of Nepal's 2025 survey record, and common-definition comparison were added after inspection. The review used the original sample membership but recalculated the rates from the independently read archives. The 94-window means use all three ages together. The pairwise tests use the maximal available dates for the associated age groups.
