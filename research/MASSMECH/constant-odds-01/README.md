# Could survey error explain the reversals?

[Two-page results note](Constant-odds-01.pdf) · [Paper 01](../four-tests/01/main.pdf) · [Methods](METHODS.md) · [Full results](summary.csv) · [Country estimates](country.csv)

In eight of 28 comparable systems in the Multiple Indicator Cluster Surveys (MICS), the percentage-point gap in upper-secondary completion widened while the richer group's odds advantage fell. Such reversals turn up fairly often in surveys drawn from a population with an unchanged odds ratio. The most difficult feature to reproduce was how far poorer young adults in several countries got above the rate implied by that ratio.

## What was fixed in advance?

The survey results and reviews were already known. Before drawing any new estimates, I recorded the [main simulation](PROTOCOL.md) and a [separate size check](MAGNITUDE_PROTOCOL.md) in Atlas Bridge and [GitHub commit 1f2bdeb0](https://github.com/TreyModels/atlas-worlds/commit/1f2bdeb0d279579db97f9220381258dae2365e83). [The receipts](freeze.json) include both hashes and Bridge timestamps. This is a follow-up to [the December 29 paper](https://github.com/TreyModels/atlas-worlds/tree/70c207ef7a1465d512725294cdddd09512d85975/research/MASSMECH/four-tests/01). The original paper and its data remain unchanged.

The main test asks how often the frequency of reversals in systems starting below 5% exceeds that in systems starting higher by at least as much as observed. I used the share of poorer 20–29-year-olds who had completed upper secondary at the first survey to separate the two groups. Within each system, I allowed completion to expand or contract while holding the richer group's underlying odds advantage fixed. The main calculation treats half of each reported sample as independent observations. All rows use 40,000 simulations. Both the five percent classification and the exclusion of undefined odds ratios are repeated.

| Comparison | Observed below 5% | Observed at 5% or higher | Difference in points | At least this difference | At least this many reversals overall |
|---|---:|---:|---:|---:|---:|
| MICS, main test | 7/11 | 1/17 | 57.75 | 1,453 (3.63%) | 3,496 (8.74%) |
| MICS outside DHS | 5/7 | 1/16 | 65.18 | 2,222 (5.56%) | 4,358 (10.90%) |
| DHS, original observation | 19/23 | 0/9 | 82.61 | 3 (0.0075%) | 268 (0.67%) |

The 23 systems in the second row form a subset of the first. The original Demographic and Health Surveys (DHS) suggested the comparison. The full MICS roster includes Nepal, whose four reported 2025 zeroes preclude the odds comparison. Niger's initial poorer rate was zero in DHS. All 29 MICS and 33 DHS pairs remain in the released inputs. The analysis uses published wealth quintile estimates only.

The main MICS comparison met the criterion in the plan. Across the six models, the same frequency ranged from 2.37% to 7.28%. At one quarter of the reported sample the result crosses the 5% decision threshold. Even with constant odds ratios the main simulation averaged 5.26 reversals per set and a difference of 30.31 points. An average of 5.26 cannot tell us how many of the observed eight were caused by sampling error. At low starting rates ordinary expansion can widen a point gap, and a small error in a rare completion rate can move the odds ratio considerably.

## How large were the changes?

In São Tomé and Príncipe, for example, holding the richer group's initial odds advantage fixed at the later midpoint gives poorer young adults a completion rate of 6.49%. Their measured rate was 14%. [The country table](magnitude_cases.csv) supplies this calculation for each usable pair. The difference earns a positive score only when the two measures move in the specified opposite directions. Every other pair counts as zero, including the one with undefined odds in each programme. The score averages over the entire roster. It measures a selected set of changes and does not estimate how much more education poorer households received on average.

The [secondary check](magnitude.csv) reconstructs the constant odds ratios independently. It gives both quintiles within a wealth group the same underlying probability. In five of the eight MICS reversals the poorer group's rate exceeded the initial-odds calculation by at least one percentage point. At half the reported sample, 171 of 50,000 sets had five or more such cases (0.342%). At one quarter, 1,088 did (2.176%). The average score was 0.705 points against 0.146 simulated at half the sample. Zero of 50,000 sets reached that value, with a two-sided 95% exact upper limit of 0.0074% on the simulation frequency. Sixteen did at one quarter. A zero count permits a small positive probability. Comparisons of simulated percentages describe the fitted model and its numerical precision.

Two checks followed inspection of the results. I removed the largest score in the observed set and separately in every simulated set. The [remaining average](posthoc.csv) was 0.462 points over 28 countries against 0.079 simulated. No repeat reached the observed average at half the sample, and 12 of 50,000 did at one quarter. The systems column includes the removed system. I also [replayed all six main scenarios](replay_sizes.csv) with their original quintile differences, checking that all 18 joint distributions matched. Between 5 and 828 of 40,000 repeats had five or more one-point reversals. These supplementary results carry no additional decision rule.

WIDE lacks the design information needed to calculate actual sampling errors from these tables. The simulations condition on fitted probabilities, observed dates and availability, and assumed within-survey dependence. They do not reproduce wealth reclassification, clustering, unequal weighting, reporting errors or changes in who belongs to a household. They cannot establish a cause for the changes, identify positional competition or turn the five percent split into a behavioural threshold.

## Reproduce

The supplied [496 cells](cells.csv) suffice for all simulations. No household files are needed. Run from this directory with Python 3.10 and the versions in [requirements.txt](requirements.txt). The full replay checks file hashes, regenerates the tables in a temporary directory and compares them with the archive. The quick option omits random draws. Both retain the originals. The PDF uses ReportLab, with Georgia and Arial where available and standard PDF fonts otherwise.

```sh
python3 -m pip install -r requirements.txt
python3 reproduce.py --quick
python3 reproduce.py
python3 results_note.py
```

For the optional source audit download the [April 2026 WIDE aggregate file](https://www.datocms-assets.com/41369/1779962350-wide_2026_apr_v2.csv) and point the second argument at the [paper directory](https://github.com/TreyModels/atlas-worlds/tree/70c207ef7a1465d512725294cdddd09512d85975/research/MASSMECH/four-tests/01). This regenerates the selection ledger and verifies every selected date and group mean. The complete replay from that file reproduced all 12 CSV tables byte for byte on the original machine.

```sh
python3 reproduce.py --wide /path/to/wide_2026_apr_v2.csv --paper ../four-tests/01
```

[Software and seeds](run.json) · [Observed and fitted margins](margins.csv) · [Simulation blocks](blocks.csv) · [Joint distribution](joint.csv) · [Selection ledger](selection.csv) · [Checksums](SHA256SUMS)

The code uses exact integer comparisons for rounded rates and ties. An initial floating-point rounding implementation in the secondary script was replaced with exact rounding for half-ties before the final replay. The main simulation already used exact rounding. No selection rule, seed, threshold, outcome or sample size changed.
