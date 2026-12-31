# Why does schooling keep expanding?

> **Grade 1 correction.** Use the [revised results](../council-dec31/alignment/README.md) for Grade 1 size and loss and the associated multiple-testing adjustments. The archived tables below describe the original run.

[Checklist and estimates](MASSMECH-review.xlsx) · [All 268 decisions](review.csv) · [Full estimates](estimates.csv) · [Insufficient support](small_groups.csv)

I went through each item in the checklist. There are 121 with an exploratory comparison, including 117 of the 119 marked for a first pass through the panels. The other two had too few suitable comparisons. For 11 items there is related evidence from a national accounting exercise, an experiment or a specific institution. A further 114 require records that are absent from the relevant project tables. The remaining 20 concern the design itself. The assessment column identifies where a comparison uses a proxy and where the question still needs different evidence.

## Staffing and pupil numbers

Where the number of primary teachers grew by more than 5% in three years, the countries had already been adding pupils faster. The gap in pupil growth between these systems and those with flat or falling staffing was 8.64 log points in the preceding three years, 8.37 during hiring and 4.42 afterwards. The difference between the last and the first was −4.22 log points (−6.22 to −2.21). The more rapidly recruiting systems still added pupils. Their average growth after the hiring period was 2.94 log points, compared with −1.48 in the other group.

The result depends on the population we want to describe. With one weight per exposed country, the difference was −4.22. Weighting exposed countries by population and retaining the same calendar comparison rule gave +2.91. Dropping each country in turn under equal weights gave estimates between −4.58 and −3.96. The first eligible period per country gave −2.43 (−6.58 to +1.72). These results make the choice of weights and repeated histories consequential. [Sensitivity checks](sensitivity.csv)

The [staffing comparison](staffing.csv) uses a common set of dates for teachers, pupils, pupils per teacher and school-age population at each level. The table gives differences in growth between the two groups, in log points. The first three columns of estimates refer to pupils per teacher. The final column adds the second and third periods.

| Level | Countries adding staff / comparison | Before | During | After | During and after |
|---|---:|---:|---:|---:|---:|
| Primary | 89 / 81 | +5.96 | −14.72 | +3.39 | −11.33 |
| Lower secondary | 34 / 32 | +0.32 | −19.02 | +1.52 | −17.50 |
| Upper secondary | 32 / 18 | +11.28 | −23.02 | +1.97 | −21.06 |
| Tertiary | 57 / 41 | +9.57 | −19.11 | +7.81 | −11.30 |

The fall during recruitment follows partly from selecting countries with large increases in the denominator. The subsequent rise in the ratio recovered only part of that difference over the next three years. A pupil–teacher ratio measures staffing intensity. Actual class sizes also depend on teaching hours, subjects, shifts and the distribution of staff.

## Money and teachers

I divided real expenditure by the population of official school age. For secondary spending the denominator covers both secondary levels. In systems where spending per child rose, upper-secondary teachers per child grew 9.58 log points more during the same interval (2.77 to 16.39). The corresponding lower-secondary difference was −3.80 (−14.70 to +7.10). The upper-secondary estimate has a Holm-adjusted p of .84. The two measures share a denominator, and the spending series does not identify how the money was allocated within secondary education. [Spending and attendance](coverage.csv)

The [donor comparison](donor_summary.csv) follows reported disbursements in constant 2024 US dollars. I subtracted each named donor from the reported official donor total for the same country, year and sector. The remainder can include another agency of the same country. For USAID, DFID and FCDO I checked that agency amounts did not exceed the corresponding country reports when available. I excluded intervals crossing the 2020 British agency transition and retained reported zeroes only.

| Primary aid | Increases | Other aid fell | Total aid flat or lower |
|---|---:|---:|---:|
| USAID | 398 | 206 | 111 |
| DFID | 77 | 27 | 13 |
| FCDO | 8 | 4 | 4 |
| IDA | 304 | 154 | 84 |

The rows count overlapping three-year periods. Among USAID increases, the other aid total fell in just over half. In 111 of 398 the fall was enough to absorb the increase. The difference in subsequent versus prior primary teacher growth between countries with rising and falling USAID disbursements was −0.01 log points (−4.87 to +4.84). For IDA the estimate was +0.65 (−5.79 to +7.09). The comparable lower-secondary aid series has too few observations. [Country periods](donor_windows.csv) · [Donor comparisons](donors.csv)

## Fertility and the next generation

The cohort comparison uses births at ages 25–39. Where the first sustained crossing below three births occurred, upper-secondary completion in the following generation rose 1.97 percentage points more than in systems remaining above three (1.05 to 2.89). Matching on initial completion, earlier change and income gave +1.86 (1.02 to 2.70). The same-region estimate was +1.29 (0.38 to 2.21). The matched comparison has a Holm-adjusted p of .002 within M040. Earlier fertility, school access and economic development may all influence the timing of the crossing.

In the opposite direction, when female primary attainment first crossed 50%, the matched change in births at ages 25–39 was +0.03 (−0.01 to +0.07). Attainment is measured at ages 20–24. This analysis uses country cohorts and cannot follow the same mothers and children.

The national annual series gives a different comparison. After a first observed sustained fall of more than 0.3 births per woman, primary-age population growth was 1.88 log points lower at five years, 6.17 lower at ten and 11.56 lower at fifteen, relative to prior growth and comparison countries. The last result has 14 exposed countries. The samples change across horizons. The 20-year comparison lacks support. [Cohorts and population](extra.csv)

## What happens between levels?

After lower-secondary completion gains of more than three points, the upper-secondary pupil growth gap was 15.96 log points. The same histories already showed a gap of 18.14 before the increase. The difference was −2.19 (−13.72 to +9.35). A direct comparison using survey transition rates has only two comparison countries. The national counts establish continued growth in the stock. The grade tables give a closer view of how it happened.

In Nepal the later grades gained 109,758 pupils. With earlier grade-to-intake ratios held fixed, the larger entering cohorts account for about 50,894, leaving 58,864. The estimate depends on reconstructed intake. In Indonesia the choice of source vintage changes the sign of the remainder. In Türkiye the promotion rules complicate the interpretation. [Grade accounting](grade_accounting.csv)

## The relational floor

The available evidence puts limits on three interpretations. First, the paid-work and wage outcomes are based on successive groups of workers. The composition of people stopping at the old level changes as others continue. Second, an advertisement can reveal a formal requirement without establishing who applied or was hired. Third, a rise in the completion of the richest fifth can coincide with a widening or narrowing gap elsewhere, depending on the dates and scale. The comparison of the first observed gain by the richest fifth has just four controls in the combined survey sample. The closest direct studies of credential recognition and information use experiments. Their original assignment rules matter.

The next decisive observation is the same job before and after an eligibility change, with applicant credentials and decisions recorded on both sides. The Philippine public posts that began accepting Grade 12 in place of two years of college offer a case of access opening. To examine family investment, we would need to know which households faced that change and how they responded.

## Methods and reproduction

The first-pass estimates use a three-year exposure window. For growth comparisons, subtract the difference in growth in the preceding three years from the difference in growth in the following three years. Level comparisons subtract the initial gap from the final gap. The column called mid_gap refers to the exposure period for the main growth comparisons. The survey analysis annualizes changes between observations and groups dates into five-year bins. The separate cohort analysis uses five-year birth groups. The paired cut and mandate comparisons reproduce the earlier study contrasts.

The exposed countries each have equal total weight. Control observations reproduce the exposed calendar weights. The regional check additionally matches region. The matched check uses up to three controls in the same year, comparing prior change, initial level and income. Countries can change groups across windows. At least five systems per group are required for a panel estimate, eight for approximate country-clustered intervals. The two small descriptive comparisons in checks.csv use their original designs. The intervals are pointwise. The Holm and Benjamini–Hochberg adjustments cover the reported tests within a checklist item. The design is exploratory, and the analyses were informed by earlier work. Shared shocks, changing composition, reverse causation and regression toward earlier trends remain material.

The [review](review.csv) crosswalk is authoritative for checklist IDs. The component tables retain source labels and may include a repeated contrast or an earlier assignment to an adjacent question. The combined estimates remove three duplicate rows and align the attendance and grade-loss tests with the checklist. The small-group table records discarded comparisons. The number of estimates is a count of specifications, with repeated country histories and alternative measures.

Use the source scripts with the frozen annual inputs in the sibling matrix-dec31 folder. The full analysis also uses the national education, ILO, cohort, public accounts and policy tables in the Atlas research tree. The named agency and WIDE scripts read the original local sources. The extracted donor and survey aggregates are included for inspection. The output folder is review. Run run268.py, extras.py, wealth.py, donors.py, further.py, checks268.py, coverage268.py and finish268.py in that order. The combined workbook is the final product.
