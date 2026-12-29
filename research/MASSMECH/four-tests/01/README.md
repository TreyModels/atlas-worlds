# The Arithmetic of Educational Inequality

The December 2026 working paper compares signed richer-minus-poorer gaps. The historical analysis uses DHS. The supplementary plan concerns WIDE's MICS aggregates. No individual records are included. The [April 2026 WIDE file](https://www.datocms-assets.com/41369/1779962350-wide_2026_apr_v2.csv) is the source. The two programmes share a publisher and some systems. Earlier project work had already used WIDE. No claim of real-time forecast accuracy is warranted.

## Reproduction

Run in this directory with Python 3, NumPy, pandas, SciPy, Matplotlib and a populated Tectonic cache.

```sh
export OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 OMP_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1 NUMEXPR_NUM_THREADS=1
python3 analysis.py
python3 run_new.py
python3 audit.py
python3 chart.py
tectonic --only-cached main.tex
```

Optionally run `python3 extract_wide.py path/to/wide_apr2026.csv` before these steps. It verifies the source hash and rebuilds inputs/mics.csv. The frozen plan is [PROTOCOL.md](PROTOCOL.md), SHA-256 62c3bb0488a7f707907c77f53fa95413c447385959db68a22c2f63963f37e35c, recorded before execution in Atlas Bridge message fd7b3636-baa1-4553-9393-5040abc25970 and archived in GitHub commit e3bd93d9. The runner checks this digest and the two analytic input digests.

The [original MASSMECH release](https://github.com/TreyModels/atlas-worlds/tree/7c92d0a0216df06b1f2afafe6dcbd512f8dc682e/research/MASSMECH) supplies inputs/changes, bootstrap and summary from dhs-advantage, predictions from dhs-saturation, and cases, sensitivity and timing (originally summary) from dhs-positional-competition. analysis.py replays the DHS odds ratios, paired direction check and timing slopes. The release supplies adjusted sign tests and jackknife intervals. run_new.py also checks the conditional timing estimator against DHS residuals before testing MICS eligibility. No records are combined across programmes.

## Reading results/

- waves.csv gives the four required cells at each stage and date. Screen codes give missing estimates, ambiguous nonempty duplicates and inadequate bases by quintile number, or the discovery exclusion. Empty rows do not count as estimates. coverage.csv counts usable dates. Zero or one rules out a paired comparison. joint_waves.csv checks nesting and bases.
- predictions.csv contains each country, endpoints, rates (proportions), gaps and changes (points), and contrasts. Secondary means upper secondary. Positive errors mean the forecast exceeded the recorded change. A win of 1 favours the fixed rule, a loss is −1, and 0 is a tie. Direction uses the original six-decimal convention and counts an unchanged prediction as a hit only for an unchanged gap. The DHS trend comparator is held fixed on resampling. For the Q5 versus Q1 diagnostic the original two-quintile trend stays fixed. The fitted shift, implied change and actual minus implied departure use the final average separately.
- scores.csv reports the same cases for each comparison. paired.csv gives equal-tail 97.5% paired intervals and approximate numerical errors of the endpoints using 20 batches. PCG64 seed 290101, 20,000 draws. The joint gain condition failed.
- dhs_upper.csv and distribution.csv cover finite contrasts. Noncompletion compares poor to rich. The other ratios compare rich to poor. sensitivity.csv and sensitivity_by_country.csv use seed 290102 and 5,000 draws at each effective base. The country set is fixed. The shares are conditional on independent beta draws and exclude design dependence and coding error.
- progression.csv gives the two exact contributions in points. timing_cases.csv is the complete set of five observed three-date cases. No MICS timing slope was estimated under the minimum-ten rule. Rates beginning with l indicate primary, y indicates conditional lower secondary, and r and p indicate richer and poorer.
- source_screen.csv and influence.csv are separate follow-up diagnostics. The former flags boundaries, all-zero endpoints, inverted rankings and changes of at least 40 points in either group. The latter omits each system in turn within stage, holding the DHS trend fixed. No suspect observation was replaced. Especially check Nepal 2025 and the higher education series before substantive reuse.

## Deviations and additions

No planned test was dropped or retuned. The conditional timing sample missed the specified minimum. The source screen, external Nepal documentation check and deletion ranges were added after inspection. An initial summary of directional hits for the historical trend used a Boolean reduction. It was corrected to count hits and checked directly against the signs before reporting. This affected no forecast or loss. Denominators are reported bases, not reconstructed effective survey sizes.
