# Guangzhou papers and supporting calculations

This archive accompanies the three Guangzhou working papers (Menefee, 2026a–c). Percentages describe simulated pupils. In the placement tables the initial top tenth is citywide, family-resource groups are ranked among Guangzhou-hukou pupils, and the final thresholds use route-adjusted scores and the size of the whole cohort. University destinations were not observed. [Experimental history, November–December 2026](EXPERIMENTAL-HISTORY.md) · [Manuscript change log](CHANGELOG.md)

## Read the results

| Question | Outputs | Interpretation |
|---|---|---|
| Where do able pupils finish? | placement.csv, score_windows.csv | The poorest and richest tenths reach the final top tenth at 44.3% and 89.7%. The corresponding Anhui-screened figures are 48.0% and 89.3%. The richest fifth comes from pupil records. Other placement groups come from saved destinations. |
| What changes under the municipal evidence? | fee_inventory_audit.csv, ordinary_fees.csv, paired_runs.csv, scenario_summary.csv | The combined rules put able local group rates at 43.9% and 89.5%. Academic entry for all non-locals rises from 42.1% to 45.8%. Exclusion among able non-locals rises from 1.9% to 4.9%. A cheaper private offer can help one pupil while public eligibility bars another. |
| What changes when the starting rank changes? | frozen/guangzhou-final/splits.csv, split_attribution.csv, split_summary.csv | Across 264 common settings the newly selected groups’ gap narrows from 34.9 to 14.0 points. The original named children’s gap widens from 19.4 to 30.6. When wealth acts through starting ability and the separate home switch is zero, neighborhood teachers rank first in 173 of the newly selected comparisons. |
| Who benefits from tutoring? | regression_summary.csv, tutoring_attribution.csv, tutoring_share_summary.csv, paired_runs.csv | For fixed senior buyers, shifting gains toward weaker starters puts the gap at 25.18 points versus 25.72. Tutoring’s share of the six-mechanism contrast falls from 9.15% to 6.52%. With remedial buying and reversed gains at both stages, the gap is 24.43. |
| Can Yang’s figures be reconstructed? | yang_wave_check.csv, yang_coverage.csv | Following the author’s item mapping and spending rule gives 67.84% in 2020 and 38.24% in 2022. Using reported classes or direct spending on the same mapped records gives 35.69% and 37.75%. The eligible frame and records with a defined indicator have substantially different age compositions. |

All placement gap columns are formed within a setting before taking medians. In scenario_summary.csv, level is the median under that rule, while delta is the median of paired changes from baseline. Differences between two medians can differ from the median of the individual differences. Percentile limits describe settings. They do not give a confidence interval for the city. split_summary.csv reports ratios of mean contributions to mean allocated contrast. The full-on gap can include background effects outside the six interventions.

## Reproduce the displayed figures

Python 3.10, NumPy 1.24.3 and pandas 2.3.3 were used for the simulations. From this directory, using the saved setting-level runs:

```sh
python3 score_windows.py
python3 summarize_revision.py
```

To regenerate setting-level comparisons from the saved design, run the commands below. Set the final integer to the desired number of workers. Each comparison uses 40,000 pupils per cohort. A fresh extraction contains no per-setting cache. Scripts use local per-setting checkpoints only during simulation. Use a fresh directory after changing the specification.

```sh
python3 build_extension.py
python3 comparisons.py 2
python3 split_attribution.py 2
python3 tutoring_attribution.py 2
python3 precision.py
python3 score_windows.py
python3 summarize_revision.py
```

The original 20,480 records are in draws.csv. destinations.csv and coalition_reference.csv store existing outcomes. The frozen family-split supplement is included under frozen/. The original model modules there are unmodified. The build script adds the actual F14r pre-exam buying rule and the dated experimental rules to produce experimental_model.py. The principal [input archive](https://github.com/TreyModels/atlas-worlds/tree/7e37e2ba/research/guangzhou-final), [original full design](https://github.com/TreyModels/atlas-worlds/tree/7e37e2ba/research/guangzhou-revision-2.6) and [December 23 paper release](https://github.com/TreyModels/atlas-worlds/tree/0cd7825f/public/guangzhou-explorer/papers) give provenance. The score_calibration_sensitivity.csv export preserves the earlier Anhui and Jilin screen analysis, including six-way shares.

The placement analysis joins the original draw identifiers. Baseline replay checks include placement and the adjusted tutoring estimate. All 264 common F13 settings match both saved full-on gaps at all three splits. All six contributions add to the specified contrast. For tutoring attribution, the original rule matches the archived coalitions with tutoring on and their tutoring allocations. Unchanged tutoring-off values come from the archive. precision.py measures within-setting simulation noise on 16 spread-out draw IDs with six fresh paired cohorts each. The median standard error of each within-setting mean paired change was 0.55, 0.35 and 0.15 percentage points for able migrant placement, the local 40/40 gap under combined access rules, and the fixed-purchase reversed-gains gap, respectively.

## What went into the new comparisons

**Fee inventory.** ordinary_fees.csv transcribes annual charges, including bundled items where itemisation was unavailable. Numbered rows and PDF pages are included. The 45 priced rows represent 2,183 places in round three and 19,118 in round four. The audit CSV covers the 91 extracted private rows, including excluded rows. The price inventory covers ordinary self-pay offers. It is not a count of every type of private place. To check the source extraction with PyMuPDF, pass the downloaded guide to `python3 list_fee_rows.py /path/to/guide.pdf`. [Guangzhou 2026 admissions guide](https://gzzk.gz.gov.cn/attachment/8/8027/8027351/10816553.pdf)

**Migrant rules.** Junior operator uses 46% as a proxy from a March 2023 compulsory-stage count, with 30% and 70% sensitivity values. Public senior-high eligibility uses 29,451/31,652 among non-locals, assigned independently of resources and attainment. Above-cutoff displaced non-locals receive at most one randomly priced, capacity-limited private offer in score order. No price is assigned to a pupil below the public line. Affordability varies from 30% through 50%. The frozen public-seat count and pooled cap are retained. Published fees do not measure each family’s willingness or ability to pay. [Guangzhou school-operator count](https://jyj.gz.gov.cn/gk/zfxxgkml/qt/rddbjyhzxta/content/post_8936176.html)

**Survey check.** The wealth aggregates from the earlier F14f exercise are in cfps_wealth_aggregates.json. The Yang reconstruction uses the author’s mapping functions and tests the indicator’s missing-value logic independently in R. Replicating this one step requires authorised local CFPS releases for 2020 and 2022 in separate year directories, and base R. Set CFPS_ROOT to the parent directory if it differs from the default, then run `python3 yang_wave_check.py`. All included household outputs are aggregate. The author’s six released supplementary files are preserved in their original ZIP under frozen/yang. Figure 1 uses a stored series. In calibration_pipeline_submission.py lines 693–694, the level and intensity targets are supplied directly. calibration_estimation_submission.R lines 425 and 655 include 2018–20. Equation (2) gives a normal inheritance shock, while calibration_pipeline_submission.py lines 321–322 and policy_simulation_submission.py lines 388–389 draw a five-degree-of-freedom Student t and floor inherited human capital. No policy or welfare counterfactual was rerun. [Yang’s paper](https://www.mdpi.com/2227-7099/14/9/415) · [Yang’s supplement](https://www.mdpi.com/article/10.3390/economies14090415/s1)

## Earlier checks reproduced in the papers

Run `python3 earlier_checks/score_calibration.py` to rebuild score_calibration_sensitivity.csv from saved runs. The three supporting tables are the archived all-intervention results (arms.csv), per-setting mechanism contributions (phi.csv) and tutoring regressions (f9.csv). Their originals are in [the frozen research archive](https://github.com/TreyModels/atlas-worlds/tree/7e37e2ba/research/guangzhou-final).

The December 21 household wealth diagnostic is included alongside the CFPS aggregates used in the papers. From this directory, `python3 earlier_checks/cfps_wealth_check.py --data /path/to/authorised/CFPS --out cfps_wealth_aggregates.json` rebuilds the aggregate export. The survey files require separate authorisation. The synthetic noise-sweep results are in earlier_checks/noise_sweep.csv and can be regenerated with `python3 earlier_checks/noise_sweep.py`.

The [income-decile audit](income-deciles/README.md) reproduces the archived income calculation, corrects the citywide group averages, tests the reconstruction against another year of Guangzhou survey data and checks pupil placement on the original cohorts.
