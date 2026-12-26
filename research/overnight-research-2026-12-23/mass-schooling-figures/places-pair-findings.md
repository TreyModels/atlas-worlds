# Did faster fertility decline predict more girls finishing secondary school?

Countries with similar gains in women’s primary schooling averaged about three additional lower-secondary completers per 100 girls on the side where fertility fell further. Country pairs often went the other way. The average upper-secondary difference fell from about two points in the early period to almost zero in the later one. Accounting for teacher growth changed the later lower-secondary estimate little, but only five of the original sixteen pairs had staffing observations on both sides. These comparisons leave open how much family size and school provision each contributed.

## Who was compared?

Each pair contains two countries where women’s primary completion rose and fertility subsequently fell. Women were aged 20–24 in the two years shown. The main fertility measure counts births at ages 25–39 using the UN World Population Prospects age-specific series. The later outcomes are changes in the female secondary completion rate from the UIS modelled series. The dates align an illustrative child born when the mother was about 27 with lower-secondary completion at about 18 or upper-secondary completion at about 21. The data link national cohorts. Individual mothers and daughters cannot be linked.

The algorithm matched each system once per comparison, requiring primary gains within three points and a difference in fertility decline of at least 0.30 births per woman. It also matched starting schooling, fertility and income. Among 146 candidate systems per period, 86 met the early comparison’s eligibility rules and 77 met the later rules. Of these, 38 and 32 could be paired. The average absolute difference in primary gains within each pair was 1.5 points in both periods. Fertility declined by an additional 0.52 and 0.54 births per woman, respectively, on the side with the larger decline. The periods overlap. [Questions and matching rules](places-pair-questions.md) · [Country inputs](places_country_inputs.csv) · [Roster with exclusions](places_roster.csv)

## What happened to girls’ completion?

Each cell shows the difference in completion gains, in percentage points, for the country where fertility fell further. Brackets give pointwise 95% intervals. Estimates give every matched pair equal weight.

| Women’s cohorts or fertility source | Pairs | Lower secondary | Pairs favouring larger decline | Upper secondary | Pairs favouring larger decline |
|---|---:|---:|---:|---:|---:|
| 1970 and 1990 | 19 | +3.31 [−1.78, +8.40] | 10/19 | +2.42 [−1.79, +6.63] | 13/19 |
| 1980 and 1995 | 16 | +2.81 [−2.67, +8.29] | 8/16 | +0.16 [−7.34, +7.66] | 10/16 |
| 1970 and 1990, births at ages 15–49 | 29 | +2.55 [−1.69, +6.79] | 15/29 | +1.66 [−1.57, +4.89] | 18/29 |
| DHS reports of children ever born at ages 40–49 | 7 | +9.20 [−8.01, +26.42] | 4/7 | +3.62 [−11.44, +18.68] | 4/7 |

The DHS comparison aligns survey dates within five years at both ends and uses national reports of near-completed fertility. Only one DHS pair had lower-secondary-window staffing on both sides. The longer UN fertility window also counts births outside the main study’s time ordering. [Named pairs and all contrasts](places_matches.csv) · [Estimates and intervals](places_estimates.csv)

## What happens when school provision is accounted for?

The main measure is growth in the total secondary teaching workforce, both sexes combined, between the dates when the two younger cohorts would have been in school. Each endpoint uses the median of available counts within one year either side of the target. The estimate at equal staffing growth is the intercept from regressing the within-pair difference in completion gains on the within-pair difference in log teacher growth. This holds staffing growth equal while allowing initial staffing, school size, location, shifts, fees and admissions to differ. Teachers may also respond to cohort size. Other columns use stage-specific staff, enrolled pupils or age-group size. Enrolment records places in use and reflects demand as well as supply.

| 1980 and 1995 women’s cohorts | Pairs | Mean difference before adjusting | Difference at equal staffing growth |
|---|---:|---:|---:|
| Lower secondary, original pairs with staff records | 5 | +5.46 | +4.81 [−25.90, +35.52] |
| Lower secondary, rematched where staff were observed | 7 | +5.23 | +5.06 [−6.65, +16.78] |
| Upper secondary, original pairs with staff records | 5 | −0.99 | +1.04 [−9.35, +11.42] |
| Upper secondary, rematched where staff were observed | 7 | +2.54 | +3.32 [−6.03, +12.67] |

In the 1970 and 1990 comparison, only three original lower-secondary pairs and two upper-secondary pairs had usable staffing data. Eleven lower-secondary pairs had total pupil counts. Their completion contrast was −0.33 points before and +0.34 points after accounting for pupil growth. There is no comparable count of available physical seats across the matched systems. [Staffing, pupil and population observations](places_resource_observations.csv)

**Which results depended on the comparison?** Adjusting the 19 early pairs for residual differences in initial girls’ lower-secondary completion, initial fertility and maternal primary gain raised the lower-secondary estimate to +9.85 points [1.52, 18.19]. The same adjustment in the later period gave +4.34 [−3.24, 11.91]. Narrowing the primary-gain tolerance to one point gave a positive later upper-secondary estimate in seven pairs. Relaxing the starting-level limits gave a later staffing-adjusted lower-secondary estimate of +5.49 [0.20, 10.77] in 17 pairs, at the cost of pairing countries starting more than 80 points apart in women’s primary schooling. Requiring close staffing growth in addition to the original starting-level limits left just three later lower-secondary pairs. Regressing completion on fertility across all eligible countries with staffing data gave +13.06 [1.30, 24.82] lower-secondary points per one fewer birth in the early period (34 countries) and +10.56 [−4.71, 25.83] later (39 countries). Those slopes use a full birth as the unit. The main paired contrast averages about half a birth. [All country regressions](places_country_regressions.csv)

**One pair in Asia.** In Bangladesh and India, women’s primary completion rose 24.6 and 21.7 points, respectively. Fertility at ages 25–39 fell 0.88 and 0.46 births per woman. Girls’ lower-secondary completion then rose 30.2 points in Bangladesh and 31.7 in India. Upper-secondary completion rose 24.6 and 31.6 points. Both systems expanded their school networks. Bangladesh counted 12,657 general secondary schools in 2000 and 16,319 in 2014. India counted about 87,700 recognised secondary schools in 2000/01 and 135,300 in 2014/15. The national categories differ, and a school count says nothing about its size. India had the smaller decline in fertility and the larger gains at both secondary stages. [Country data](places_country_inputs.csv) · [School categories, original tables and precision](places_school_sites.csv)

## Reproduce the analysis

Run the commands below in this directory. Archived-input mode needs Python, NumPy, pandas and SciPy with the MILP solver. The independent verification uses base R.

```sh
python places_pairs.py --from-archive
Rscript places_verify.R
```

Raw rebuild mode uses `python places_pairs.py --raw /path/to/overnight-research-local`. Supply the two UIS releases listed by hash, with the SDG file under `comparative-transitions-dec26/sdg202611.zip` and OPRI under `astra-inputs/OPRI-202602.zip`. The adjacent feedback cohort and survey-pair CSVs provide women's schooling, fertility and baseline income. The unadjusted intervals use paired t intervals. Adjusted intervals use HC3 standard errors with residual t degrees of freedom. They condition on which countries matched, do not propagate uncertainty in the reconstructed country series, and are unadjusted for the number of comparisons. Raw and archived modes reproduced identical matches, estimates, regressions and exclusion files. The R script independently checks country contrasts, the eight main intervals and four later staffing adjustments.

[Analysis script](places_pairs.py) · [Independent verification](places_verify.R) · [Underlying girls’ completion rates](places_education_observations.csv) · [Input hashes](places_input_hashes.json) · [Cohort construction and original data sources](feedback-findings.md) · [UIS source notes](../comparative-transitions-dec26/SOURCES.md)
