# How I compared the nine explanations

## Reproduction

Use the bundled national aggregates. From this directory, in an isolated Python environment, run the commands below. The local run used Python 3.10.2 and the versions in requirements.txt.

```sh
python3 -m pip install -r requirements.txt
python3 -B verify.py
python3 -B replay.py
python3 -B figure.py
```

The replay creates a temporary directory, fits the models, computes the follow-ups and checks the hashes of 35 CSV files against the release. A second local run reproduced all 35 byte for byte. Numerical libraries can change the last digits. The figure command separately renders the PDF and PNG. SHA256SUMS covers the distributed files, excluding itself. No restricted survey data enter the analysis.

I posted the [plan](PLAN.md) to Atlas Bridge at 14:56:48 UTC on 29 December 2026 (191ef44d-6c31-4845-88ca-2946dd20d7d0). The [implementation rules](RULES.md) and [input and code hashes](LOCK.sha256) followed at 14:58:56 (33aacea3-81a8-4bfd-866e-10c24b0b7299). The archives and earlier results were familiar. These are retrospective forecasts on held-out systems and dates. The lock applies to this comparison only.

## What the variables measure

The [manifest](data/SOURCES.sha256) identifies the upstream inputs. [Extraction](extract.py) starts with Atlas revision 6038f5f0caaab3254036b3448e16f5d65af9d72e. Rebuilding the three input files from upstream also requires two archived bulk files, SH.IMM.IDPT.json and ilo_activity. Supply the repository and auxiliary directories as the two arguments to extract.py in a working copy. Those two raw downloads are unnecessary for replay. The released observations include agency estimates and revisions. Reporting lags prevent treating these as real-time forecasts.

* The [national panel](../pattern-comparison/METHODS.md) supplies UNESCO UIS pupil counts, official age populations, private shares, financing and ILOSTAT employee pay. In the tables, secondary means upper secondary for enrolment. The spending series combines lower and upper secondary. The school-age denominator and enrolled population can change independently.
* [Compulsory duration and connections](../regional-alternatives/METHODS.md) use UIS via WDI SE.COM.DURS and CEPII GeoDist. Border peers and non-border peers with a common official language come from the archived within-region network. I excluded the system itself. I required three other systems for the regional level gap and ten for outside-region averages. Other systems' histories through the origin enter peer measures even if they share the held-out fold.
* Economic indicators include PPP income per person, output per worker, fertility, urban and wage employment shares, tax share, electricity coverage and DPT vaccination coverage. For ILOSTAT farming and public administration, defence and compulsory social security, I divided employment by total employment within the same classification and source. I used both sexes, unflagged BA or BB series and the first eligible source in lexical order. The latter sector gives only a rough measure of state reach.
* The credential test interacts broad adult attainment with wage employment and with a decline in relative pay. The primary comparison uses adult lower-secondary attainment. I took the latest available stock within four years. Only 111 of 1,011 tertiary growth forecasts had a complete set of credential measures. These data omit employers' entry rules.
* The motor uses UIS household funding across levels as a share of GDP, log real government education spending per resident and the log employee pay ratio. I added 0.5 to each standardised measure, set negative values to zero, multiplied them and capped the product at two before standardising it. The additive comparison omits this product. Pay also enters the human capital model. Removing one block leaves any terms supplied by another. This particular interaction captures one possible form of complementarity. Public revenue, job openings and household aspirations could operate on other schedules.

## What a forecast could use

I trained on windows starting in 2002 or later. At each origin I excluded the test system's entire fold out of five and every training window ending that year or later. I required 40 training rows in 12 systems. The [calendar](results/expansion_calendar.csv) records the split. For expansion I measured the gross ratio three years ahead less the current ratio. Persistence asks whether this difference is positive among systems with a positive preceding three-year change. The headcount check uses 100 times the change in log pupils. Forecast origins ran from 2012 to 2021. Each core model used the outcome's starting level, its square and previous change, plus log income and its change.

For mandates, 2012–23, I used positive reported duration at the origin and an increase of at least one year the following year retained a year later. The history variable indicates a sustained extension in the three prior years. I used upper-secondary proxies for the national decision. Neither a new school system nor the grade affected can be inferred from an extension.

For each missing auxiliary predictor I drew from up to ten nearby training rows in other systems, using distances on scaled core variables. I used common random ranks, averaged 20 fitted forecasts and checked training medians. A variable with fewer than two donor systems contributed no variation. The donor averages beat medians in 168 of 318 [masking checks](results/masked.csv). This exercise assesses recovery of reported values. Missing observations may differ systematically. I left outcomes, core histories and dated pay or policy episodes unfilled. All three motor inputs were available together in 179 primary, 319 upper-secondary and 316 tertiary growth forecasts.

[Scoring](score.py) uses country-weighted ridge regression with penalty 0.10 and standardised predictors clipped at three standard deviations. I bounded predicted probabilities at zero and one. I averaged squared probability error for binary outcomes and absolute error for changes, first within each system, then across systems. A positive gain means a reduction in error. Each of seven outcomes supplied nine comparisons against the baseline, one for all blocks together and one for the interaction against its additive counterpart. The two clear losses were the combined upper-secondary growth model and the international trend model for primary persistence.

I resampled whole systems in pairs of forecasts 50,000 times, using percentile tails of 0.025/77 each. The resulting intervals are approximate and conditional on fitted predictions. They preserve repeated observations within a system. They omit refitting uncertainty and dependence between systems. This correction covers the 77 stated comparisons. It cannot account for the project's earlier search. Region omissions and date splits rescore existing predictions. The [component](results/components.csv) and [one-year separation](results/timing.csv) checks followed inspection. Only the extra predictors move back a year, leaving the baseline and evaluation cases fixed. The measured subset requires those predictors at both dates.

## Two descriptive comparisons

I matched each extension to up to three systems in its region and year without an immediate extension. Distance used standardised enrolment, income, their prior changes, prior change in the age population and compulsory duration. I averaged controls for each event, then events within each system. Controls may recur or extend later. See [sensitivity checks](results/law_followup.csv). These comparisons and the pay histories use origins from 2002 through 2021.

I compared ILOSTAT mean monthly employee earnings for basic versus less than basic, intermediate versus basic and advanced versus intermediate education. A fall means at least five log points over three years. Stable means less than five in absolute value. Source and notes must agree at both endpoints. A persistent low advantage also requires four consecutive readings at or below a ratio of 1.10 after the fall. Pay gaps reflect who works and how much they work as well as schooling.

The [first eligible periods](results/first_pay_cases.csv) can differ by outcome. The [paired comparison](results/paired_pay.csv) averages all eligible periods of each type within the same system. Periods may overlap. Exploratory intervals use 20,000 system draws and 12 comparisons. Eurostat household purchases per resident cover preschool plus primary, all secondary or tertiary (CP101, CP102, CP104). I compared signs of changes in real purchases and government spending where both were available. These series have different units and coverage. I did not add them.
