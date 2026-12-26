# Where does the path from secondary graduation to a first degree narrow?

Once people applied, more went without an offer than received an offer and did not start in 15 of the 16 systems that reported both outcomes. Denmark contributes one of those 15 by just 0.065 percentage points. Counting differences of one point or less as ties gives 14 systems with a larger loss at admission, one tie and one system with a larger loss after admission. France had about five people without an offer and thirteen with an unused offer per hundred applicants. The unit throughout this comparison is a person who applied to at least one programme. [OECD sources and definitions](https://www.oecd.org/en/publications/education-at-a-glance-2025_1c0d9c79-en/full-report/piaac-what-admission-systems-are-used-in-tertiary-education_ae820fda.html)

## The three stages

| Question | Population at the start of the step | Coverage |
|---|---|---|
| How many recent graduates applied? | All graduates of a defined secondary cohort | No linked cohort in the OECD table. A separate Finnish series follows spring matriculation examination passers. |
| How many applicants received at least one offer? | People who applied | 16 complete rows, one combined acceptance figure for Slovenia and one acceptance figure under Scotland’s reporting convention |
| How many accepted applicants started studying? | People who received at least one offer | 16 rows distinguish both outcomes for accepted applicants |

The [20-system results](system-results.csv) use the named systems in OECD Figure D6.6 and the person-level percentages in Table D6.4. The figure contains 20 systems. The text also refers to 19 systems reporting acceptance status. Neither number describes the systems that supply three separate percentages. Australia appears in the table with applicant gender shares and no acceptance outcomes. The figure excludes Australia. Czechia and the Flemish Community report 2023. The other 18 rows report 2024. First-degree programmes include bachelor’s programmes, applied higher education and long first master’s degrees. [OECD workbook](https://stat.link/ralvtj)

## What happened after application?

Rates below use the source precision for calculations. Displayed percentages have one decimal place. The first three numeric columns have the same denominator. The final column measures the share of accepted people who started. An empty source category is shown as a dash.

| System | No offer (%) | Offer, did not start (%) | Offer, started (%) | Started per 100 accepted |
|---|---:|---:|---:|---:|
| France | 4.8 | 12.7 | 82.5 | 86.7 |
| Greece | 9.5 | 3.0 | 87.4 | 96.7 |
| Slovak Republic | 13.9 | 10.3 | 75.8 | 88.0 |
| Czechia | 17.2 | 3.6 | 79.1 | 95.6 |
| Slovenia | 19.0 | — | — | — |
| Spain | 19.8 | 1.2 | 79.0 | 98.5 |
| Israel | 21.4 | 13.8 | 64.8 | 82.4 |
| Denmark | 22.3 | 22.2 | 55.4 | 71.4 |
| Lithuania | 25.1 | 12.7 | 62.2 | 83.0 |
| Chile | 28.7 | 18.2 | 53.0 | 74.4 |
| Norway | 29.8 | 27.4 | 42.8 | 61.0 |
| England (UK) | — | — | 68.8 | — |
| Hungary | 33.5 | 6.0 | 60.5 | 90.9 |
| Luxembourg | 36.5 | 17.7 | 45.8 | 72.2 |
| Estonia | 36.9 | 18.3 | 44.8 | 71.0 |
| Türkiye | — | — | 58.7 | — |
| Flemish Comm. (Belgium) | 58.0 | 1.6 | 40.4 | 96.2 |
| Finland | 59.4 | 11.8 | 28.8 | 71.0 |
| Sweden | 60.5 | 4.5 | 35.0 | 88.7 |
| Scotland (UK) | 65.6 | — | 34.4 | — |

The [summary](comparison.csv) gives each system equal weight. Across the 16 complete rows, the median share of applicants who went without an offer was 26.9%. The median share who received an offer and did not start was 12.2%. Each median uses its own distribution. Dropping the Flemish Community leaves 13 clear admission-stage losses, Denmark’s near tie and France. The OECD says system-wide applicant counts are unavailable for the Flemish Community and that health and welfare account for at least nine tenths of recorded applications there. Greece includes some repeat candidates, Luxembourg covers public institutions and Lithuania covers only the private institutions in its central admissions system. Denmark excludes withdrawn applications from its applicant status distribution. [OECD coverage notes](https://www.oecd.org/en/publications/education-at-a-glance-2025_1c0d9c79-en/full-report/piaac-what-admission-systems-are-used-in-tertiary-education_ae820fda.html)

The risk to a person who reaches a step gives a second answer. In 13 of 16 systems, applicants had a higher chance of rejection than offer holders had of failing to start. France, Denmark and Norway went the other way. In Norway, 29.8 of every 100 applicants went without an offer and 27.4 received one and did not start. Only 70.2 people reached the offer stage, so those 27.4 account for 39.0% of offer holders. The larger loss in people and the higher risk for an individual can occur at different steps.

Slovenia reports that 81.0% received an offer and combines both outcomes for those people. England and Türkiye report the share who received an offer and started. These give lower bounds on the share who received an offer. Scotland reports 34.4% accepted and studying and 65.6% rejected. It codes the unused-offer category as inapplicable, which leaves no independent measure of take-up. All four remain in the country table and outside the 16-system comparison.

## Before application

The OECD applicant totals include international applicants and people who left secondary school in earlier years. Dividing them by one year’s domestic graduates would mix populations. An imputation cannot recover the overlap from these margins. The [Finnish cohort calculation](finland-cohort.csv) shows what can be measured when a statistical office follows the same people. Of 26,027 spring 2024 matriculation examination passers, 75.6% applied in that year to a university, a university of applied sciences, or both. In that cohort, 32.2% started in one of the two sectors. The 43.4-point gap compares two cohort shares. The national table gives no split of this gap by offer status. It covers the matriculation route, and applies only to the year of graduation. The OECD all-applicant figures cannot supply the missing cohort split. [Statistics Finland, table 13ry](https://pxdata.stat.fi/PXWeb/pxweb/en/StatFin/StatFin__khak/13ry.px)

For the massification study, this locates a limit to the claim that a larger graduating class will produce a larger entering class. Enough people had already applied in several systems for a substantial share to go without a place that year. The figures show where progression stopped in the recorded admission cycle. They cannot tell us whether extra places would have filled, how many qualified graduates chose against applying, or whether admissions caused the earlier historical pattern.

## Calculation and replication

Run `python3 analyze.py` in this directory. It uses the archived numeric extracts and the Python standard library. To refresh the extracts, download the [original workbook](https://stat.link/files/1c0d9c79-en/ralvtj.xlsx), install openpyxl and run `python3 extract.py /path/to/ralvtj.xlsx`, followed by `python3 analyze.py`. The extractor verifies the workbook SHA-256 and queries [Statistics Finland’s PxWeb API](https://pxdata.stat.fi/PxWeb/api/v1/en/StatFin/khak/13ry.px) for 2024, the whole country and both sexes combined.

* [OECD input](oecd-source.csv) preserves the source row, year, numeric cells and adjacent flags for columns C, E and G. The figure supplies the roster. The table supplies the rates. For fully reported rows, accepted = studying + accepted and not studying. Take-up = 100 × studying / accepted. The common-denominator comparison subtracts unused offers from rejections. The conditional comparison compares the rejection percentage with 100 minus take-up. Each uses unrounded values. The one-point band is a descriptive sensitivity check. It has no statistical confidence interpretation. No country totals are pooled.
* The script allows a discrepancy of 0.02 points in each complete row. Finland’s published percentages sum to 100.0069. The analysis retains the published values. The flags distinguish missing (m), inapplicable (a) and included in column 1 (x(1)). Slovenia’s column 1 carries a differing-definition flag (d). Figure D6.6 confirms that this value covers all accepted applicants.
* [Finnish input](finland-source.csv) preserves the published national percentages. The application calculation sums three mutually exclusive destinations, university only (47.1%), university of applied sciences only (12.3%) and both (16.2%). Immediate starts sum to 20.9% + 11.3%. All inputs use the spring graduating cohort as the denominator. [Statistical release](https://stat.fi/en/publication/cm1g5e0967rcd08uha6j7gnar)
