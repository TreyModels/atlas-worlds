# Fractured-Land replication and measurement comparison

[REPORT.md](REPORT.md) updates automatically after each completed history. [BATCH-STATUS.json](BATCH-STATUS.json) records the completed count. The planned batch is thirty preferred-specification histories, seeds 1001–1030, each covering 500 five-year periods. The batch is stopped; no substantive histories completed. A serial batch would be expensive and requires a separate decision to resume. Short instrumentation checks do not enter the substantive counts.

The authors' recovered `Maincode.R` supplies all transition decisions. `run.R` evaluates the original specification blocks, loads the original full-world inputs and inserts deterministic observation hooks. It disables drawing and replaces the driver's local paths and parallel launch machinery. It does not add an institution, change a conflict rule, induce a collapse or replace the world with separate regional simulations. `PLAN.md` declares the measurements and the two observational identity conventions.

The original script reindexes its polity list after extinction. Its origin-cell attribute is inherited by multiple descendants and is used by the model; it is not a unique government ID. Our extra labels never enter model decisions. Strict labels terminate a parent when it splits into disconnected pieces. The sensitivity convention retains the parent's label in its largest component. Seceding singletons get new labels in both cases. `measure.py` checks both label systems describe identical realized partitions and reproduce the original HHI and largest-state series.

## Source and input provenance

The Harvard deposit is [doi:10.7910/DVN/OSTVNR](https://doi.org/10.7910/DVN/OSTVNR). Direct metadata requests timed out and indexed individual file downloads returned errors. The local source was recovered from a pinned public mirror, not its separate Python rewrite. All fifteen recovered files match the official DataONE catalog's names and exact sizes, and each matches its pinned Git blob. Official content checksums could not be retrieved; this is not a checksum-authenticated download from Harvard. [Provenance](source/PROVENANCE.json)

The independently accessible author-linked August 2022 archive contains a substantively different earlier main script. The recovered older script and its version diff are preserved under `mirror-discovery/author-aug2022`; that confirms the source family but does not authenticate the later deposit's bytes. It is not used in the simulations.

[INPUT-SETUP.md](INPUT-SETUP.md) explains how original polygon order, exact DBF values and adjacency are preserved without installing retired graphics packages. Every ordered land-neighbor list agrees between the unchanged historical spdep C kernel and an independent Python implementation. `inputs/INPUTS-READY.json` hashes the prepared input files; `inputs/cell-area.json` records the nominal full-cell area. The prepared RDS retains DBF numeric bits and types rather than round-tripping the simulation attributes through CSV. The authors' exact spatial-package versions and published random seeds are not pinned in the archive.

## Replay and execution

Prepare inputs using the commands in `INPUT-SETUP.md`. Python needs NumPy, pandas and SciPy; R needs the recommended `foreign` package and a C toolchain for the original neighbor kernel. The example Python environment is an existing local environment, not a portable dependency lock.

Run paired checks in fresh directories from the repository root:

```bash
Rscript research/frontier-atlas/fractured-land-remeasurement/run.R Preferred 1001 3 research/frontier-atlas/fractured-land-remeasurement/runtime/check-plain 0
Rscript research/frontier-atlas/fractured-land-remeasurement/run.R Preferred 1001 3 research/frontier-atlas/fractured-land-remeasurement/runtime/check-observed 1
Rscript research/frontier-atlas/fractured-land-remeasurement/compare.R research/frontier-atlas/fractured-land-remeasurement/runtime/check-plain research/frontier-atlas/fractured-land-remeasurement/runtime/check-observed research/frontier-atlas/fractured-land-remeasurement/instrumentation-validation.csv
```

The completed replay matched every returned field, full final territory list, origin attributes and RNG state by exact R `identical()` comparisons. Source hashes are in `instrumentation-validation.json`. The three-period check does not establish reproduction of the publication's particular random histories.

```bash
/Users/treymenefee/code/ooa-coast-vs-herds/.venv/bin/python -m unittest discover -s research/frontier-atlas/fractured-land-remeasurement -p 'test_*.py'
```

The batch was stopped. `JOB.json` records the former launcher and log; its PID is historical. No full history completed. The partial output in results/Preferred/seed1001 and the earlier interrupted attempt are excluded. A 500-period history was estimated at roughly 67 minutes at the observed 8 seconds per period; thirty histories would take roughly 33 hours serially. Do not resume the batch without a new scope decision. The existing incomplete directory prevents a normal restart; preserve it and use a fresh output directory if a future run is authorized. Completed outputs are reused only when the recorded configuration and source hashes match. An incomplete output directory stops a restart for diagnosis; it is never silently treated as a completed history. An initial launch was interrupted during process transfer at period 48; its partial files are preserved under `runtime/interrupted-seed1001` and excluded. The same seed and configuration were restarted before any full-history outcome was available.

After each completed history, `run_batch.py` losslessly compresses both regional ownership panels, verifies every archived array before removing its generated raw binary, applies the measurements, and updates the report. `owners.npz` retains the full 501-observation panels for remeasurement. Original R results remain in each run's `original-result.rds`. Logs and the authors' filesystem progress markers are environment artifacts and gitignored.

Rerun observation independently with:

```bash
/Users/treymenefee/code/ooa-coast-vs-herds/.venv/bin/python research/frontier-atlas/fractured-land-remeasurement/measure.py --runs research/frontier-atlas/fractured-land-remeasurement/results/Preferred --area-metadata research/frontier-atlas/fractured-land-remeasurement/inputs/cell-area.json --output research/frontier-atlas/fractured-land-remeasurement/measurement
```

This command rejects partial, malformed or padded histories. No completed `run.csv` histories currently exist; measurement requires complete histories. `measurement/measurement-provenance.json` hashes the actual observation files and the inherited recurrence function. Both identity conventions are repeated readings of each history, not twice as many independent simulations.
