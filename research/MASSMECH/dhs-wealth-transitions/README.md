# Where did the schooling gap between rich and poor narrow?

In the Philippines, people from poorer households gained on those from richer households in secondary completion. At the same time they fell further behind in education beyond secondary school. I asked whether the gap at one level tended to widen *more often* in countries where it narrowed at the level below.

The answer depends on what we compare. In 20 of the 26 countries where the primary gap narrowed, the upper-secondary gap widened. Yet it also widened in **all ten** countries where the primary gap did not narrow. The second comparison gave much the same result. The surveys show how often richer households pulled ahead at the next level. They give little reason to attribute that widening to poorer households catching up at the previous one.

## What happened at all three levels?

Thirty-three countries other than the Philippines had estimates at all three levels on the same two survey dates within each country. The primary gap narrowed in 23 countries. In six of those 23 the upper-secondary gap also narrowed. In two of those six the gap in completing two years of higher education narrowed as well. Every country where the gap narrowed at a higher level also recorded a narrowing at each level below it.

| Changes between the first and last comparable surveys | Countries |
|---|---:|
| Wider at all three levels | 10 |
| Narrower at primary only | 17 |
| Narrower at primary and upper secondary, wider in higher education | 4 |
| Narrower at all three levels | 2 |

The four were Albania, Bolivia, Colombia and Sierra Leone. Egypt and Tajikistan recorded narrowing at all three levels. This ordering emerged when I put the two comparisons together. It describes **which levels changed over the same period**. It gives no date for when the gap at each level began to close.

[Download the figure as a PDF](wealth-transitions.pdf) · [Country estimates and exceptions](nesting_by_country.csv)

![Changes in education gaps by country and level over common survey dates](wealth-transitions.png)

I used the [DHS rows in UNESCO's World Inequality Database on Education](wide/README.md) (WIDE). Each gap subtracts the mean rate in the poorest two asset quintiles from the mean in the richest two, giving each quintile equal weight. The measures are primary completion at ages 15–24, upper-secondary completion at 20–29 and completion of at least two years of higher education at 25–29. These are different groups of people. The survey dates differ across countries. The records tell us their household circumstances at interview, which their own education and earnings may already have affected.

### How stable was that ordering?

The [additional checks](nesting_summary.csv) followed inspection of the results. Using only the richest and poorest quintiles preserved the ordering. So did substituting lower for upper secondary or requiring four years of higher education. With current higher attendance at ages 18–22, four countries broke the pattern. With a minimum reduction of five percentage points, Albania and Tajikistan qualified at upper secondary but fell short at primary. Albania's primary gap narrowed by just 0.22 points, compared with 18.72 at upper secondary.

Across 60 intervals between consecutive surveys covering all three levels, the ordering broke five times. The exceptions were Burkina Faso, Bangladesh twice, Nepal and Sierra Leone. In Nepal from 2016 to 2022 the gap in higher education narrowed by 10.62 points while primary and upper-secondary gaps widened by 3.45 and 6.62 points. Using only the latest two surveys per country left two exceptions, Nepal and Sierra Leone.

As a reference calculation, hold the three counts of narrowing countries fixed at 23, six and two. If each stage's set of countries were selected independently and every allocation were equally likely, the probability of perfectly nested sets would be

$$
\frac{\binom{23}{6}}{\binom{33}{6}}\,
\frac{\binom{6}{2}}{\binom{33}{2}}=0.00259.
$$

Countries start at very different levels of schooling. The measures also share institutions, surveys and some ages. These features make the independence assumption implausible. I noticed the pattern after seeing the data, so the calculation describes one artificial comparison and has no standing as a new confirmatory test.

## Did a narrower gap below predict a wider one above?

I used all countries with at least two common survey dates for each pair, setting aside the Philippines throughout. The [WIDE inventory](wide/endpoints.csv) covers 69 countries with DHS wealth estimates. The first comparison has 36 eligible countries and the second has 33. The median intervals were 13 and 12 years. The first four numerical columns give every combination of the two directions.

| Lower → upper measure | Lower narrowed, upper widened | Lower narrowed, upper did not widen | Lower did not narrow, upper widened | Neither | Upper widened if lower narrowed | Upper widened otherwise |
|---|---:|---:|---:|---:|---:|---:|
| Primary → upper secondary | 20 | 6 | 10 | 0 | 20/26 (77%) | 10/10 (100%) |
| Upper secondary → two years of higher education | 4 | 2 | 27 | 0 | 4/6 (67%) | 27/27 (100%) |

Among the 20 countries in the first column of the first row, the poorer group's primary completion rose in all 20, and its upper-secondary completion rose in 19. In Bangladesh, for instance, the poorer group gained 11.1 points in upper-secondary completion. The richer group gained 25.2. A widening gap can accompany substantial progress for poorer households.

Two-sided Fisher tests of association gave probabilities of .157 and .028. Adjusting for the two planned WIDE comparisons by Holm's method gave .157 and .057. The second association points in the opposite direction from the prediction. [Country resampling](sequence_summary.csv) cannot generate an exception to the observed 10/10 or 27/27. I therefore added [conservative intervals](rate_bounds.csv) after seeing the empty cells. For the difference between the last two columns they span −46.4 to +27.8 points and −81.6 to +12.0 points. These bounds combine two 97.5% exact binomial intervals, assuming independent countries. WIDE lacks the survey information needed to quantify uncertainty in each country's direction. The available countries also form a selected sample.

The starting position matters. Requiring all four starting group rates to be between 5% and 95% left four countries per pair. In [continuous comparisons](sequence_models.csv), I regressed the change at the higher level on the amount of narrowing below. Holding initial rates in both wealth groups at both levels and years elapsed fixed, the slopes were −0.30 [−0.60, +0.005] and −0.21 [−0.51, +0.08]. The corresponding annual-change intervals also include zero. Conditioning on noisy starting measures can itself affect the relationship. The [other checks](wide/summary.csv) include primary to lower secondary at the same ages, alternative sample cutoffs, and a further comparison of lower and upper secondary.

### Which came first?

The [timing checks](sequence_windows.csv) compare changes in one survey interval with changes in the next. Countries contribute equal total weight, divided across their intervals. For primary to upper secondary, 23 countries supplied 29 sequences of three surveys. The upper gap widened in a weighted 69% of later intervals after narrowing below and 100% after other changes. For upper secondary to higher education, 21 countries supplied 27 sequences, with corresponding rates of 80% and 93%.

I then reversed the timing using the same surveys. Where the lower gap subsequently narrowed, the upper gap had already widened in 75% of earlier intervals versus 82% elsewhere for the first pair, and 100% versus 96% for the second. With four successive surveys the two changes no longer share a survey date. Each comparison then has six sequences in five countries. In the first pair every later upper gap widened. In the second no earlier lower gap narrowed. Neither leaves a useful contrast.

## What the household surveys can tell us directly

The [local archive](survey_notes.md) contains household member files for Cambodia, Indonesia, the Philippines and Vietnam. Seventeen standard DHS surveys passed the whole-survey checks. Here I can pool respondents in the top two and bottom two quintiles with survey weights, use the same age range at every stage, account for clustering and measure the proportion who went on among those who reached the preceding stage. The standard secondary recode follows each country's school system. Higher education includes participation without a degree. This comparison and WIDE have different definitions and overlap in source material. I kept their counts separate.

Each entry below is the change in the top-minus-bottom gap among adults aged 25–34, in percentage points. Negative numbers mean narrowing. The final column uses only those who reached the first level, on the very same survey dates. The intervals in that column are pointwise 95% survey intervals.

| Country and survey dates | First level | Next level | Change at next level among those reaching the first |
|---|---:|---:|---:|
| **Primary → secondary** | | | |
| Cambodia, 2010–2021/22 | −10.75 | +9.46 | +3.11 [−2.73, +8.95] |
| Indonesia, 2002/03–2017 | −8.71 | +4.95 | +3.59 [+0.11, +7.06] |
| Vietnam, 1997–2002 | +2.28 | +9.53 | +10.66 [+4.62, +16.71] |
| Philippines, 1993–2022, original case | −10.44 | −11.10 | −12.22 [−15.86, −8.58] |
| **Secondary → higher** | | | |
| Cambodia, 2014–2021/22 | +7.07 | +7.41 | Insufficient sample |
| Indonesia, 2002/03–2017 | +4.95 | +12.08 | +2.69 [−2.25, +7.63] |
| Philippines, 1993–2022, original case | −11.10 | +7.67 | +4.70 [−1.05, +10.44] |

In Cambodia and Indonesia both primary narrowing and secondary widening survive the [joint survey uncertainty check](endpoints.csv). Neither pair clears it when I restrict the secondary comparison to primary completers. Vietnam's primary change is uncertain, and too few people reported higher education in the relevant groups for a comparison. In the two countries available beyond secondary, the gaps widened at both stages. The local data give no group with narrowing secondary gaps against which to compare them. The [direction tables](summary.csv) have empty margins at both ages, so Fisher tests and adjusted regression slopes cannot be estimated usefully.

Among 30–39-year-olds the primary gap narrowed and the secondary gap widened in all three comparison countries, though only Indonesia cleared both uncertainty thresholds. Indonesia alone supports the comparison above secondary at those ages. It widened at both levels. The two age bands overlap. The geographic coverage of the 2002–03 Indonesian survey also differed from later waves. A [further check beginning in 2007](indonesia_2007.csv) gives −6.99 points at primary, +1.50 [−1.62, +4.63] at secondary and +8.11 at higher education through 2017.

In the original Philippine case the gap above secondary widened by 7.67 points. Among secondary completers the estimated widening was 4.70 points, with an interval spanning zero. The two figures answer different questions. The [arithmetic breakdown](components.csv) holds the fraction progressing at its average across dates and then does the same for the fraction completing the earlier level, separately within each wealth group. The surveys cannot show whether a household kept a child in school because other children had begun to graduate.

## Replication

The [comparison plan](protocol.md), [survey rules](dhs_protocol.md), [WIDE plan](wide/protocol.md) and [timing extension](sequence_protocol.md) were recorded before inspecting their respective new results. The broader project had used some of the sources before. The three-stage ordering and its sensitivity checks, binomial bounds, Indonesian date change, component accounting and lower-to-upper-secondary comparison are exploratory additions. [Independent checks](QC.md) cover the estimates, dates, country counts and overlap with earlier work.

From this directory, verify the files before regeneration. The following commands use released aggregates. A Python 3.10 environment with NumPy, pandas, SciPy and Matplotlib is sufficient.

```sh
shasum -a 256 -c SHA256SUMS
python3 compare.py
python3 sequences.py
python3 nesting.py
python3 components.py
python3 qc.py
python3 plot.py
```

[Survey extraction instructions](survey_notes.md) require separately authorized DHS files. [WIDE instructions](wide/README.md) identify the original public file. This package contains no household records. All reported intervals describe associations or differences. None identifies a causal effect of widening access at one level on inequality at the next.
