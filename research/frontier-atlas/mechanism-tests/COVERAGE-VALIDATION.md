# Independent review of political coverage and initial collections

The saved batch agrees with the declared finite design. This review read `coverage.py`, `test_coverage.py` and `PLAN.md`, recomputed diagnostics and measurement outputs from saved trajectories, and checked file hashes. No new simulation histories were run. The one supplied coverage unit test passes.

## Checks passed

* The design generator produces 320 distinct configurations. The outputs contain exactly 320 records, 112 marked reused and 208 new. The new trajectory directory contains exactly 208 CSVs.
* Every configuration has metadata, a map and a trajectory. All 320 metadata records' map and trajectory SHA-256 values match their current files. Full-authority paths point to the prior outputs and the full-authority task branch makes no simulation call.
* Every trajectory contains exactly 401 observations at elapsed years 0, 5, …, 2000. Assigned plus unassigned reporting-window area conserves total reporting-window area.
* Recomputing preparation from every saved map reproduces every recorded initial authority multiplier, domain receipt total, regional receipt total and initial assigned area. The first recorded regional receipts also match the prepared state.
* Quarter authority multiplies all initially assigned cells' authority by 0.25; unassigned cells retain zero. Population and political assignments are preserved. The supplied unit test checks both regions on a filled-map example.
* Matched-total domain receipts equal original-map full-authority domain receipts to a maximum relative discrepancy of 2.22×10⁻¹⁶ across the matched configurations.
* Recomputing `measure(elapsed, largest_km2, 1e6, 50, .8)` reproduces the saved formation, loss and return fields for every configuration.
* All earlier artifact manifests remain unchanged: checkpoint 327 files verified; recurrence continuation 554 files verified; measurement review 22 files verified. No mismatches or missing files were found. The recurrence manifest also verifies the inherited engine, measurement code and reused maps/trajectories.

## Qualifications that matter for interpretation

**Initial matching is over the full simulation domain, not the reporting window.** This is coherent with the model's use of whole-domain resources, but the geographical scope must remain explicit. In the matched-total arm, initial receipts *inside the European reporting window* are still 2.356 times the original full-authority control's regional receipts. In East Asia the corresponding ratio is 0.942. These values are the same across the six filled maps within each region because the fill operation assigns the same inhabited cells regardless of their synthetic political partition. The uniform authority multipliers are approximately 0.2443 in Europe and 0.6437 in East Asia.

The matched arm therefore holds total domain receipts fixed while redistributing those receipts geographically and among governments. It cannot support a claim that Europe's initially available in-window fiscal resources were held fixed. A surviving effect can rule out an explanation solely by the increase in the whole-domain initial total; it cannot isolate political coverage, initial local receipts, fragmentation or subsequent recovery separately. This agrees with the design's stated limitation, provided the report specifies the domain.

**The durable-formation outcome is regional.** It requires the regional maximum to stay above one million km² for 50 observed years, while the identity of the qualifying government may change. It does not demonstrate that the same government controlled that area for 50 years. Label it a durable regional large-state presence or retain the explicit leader-change qualification whenever using “formation.” This is the same definition used in the preceding measurement work, so it is not an implementation discrepancy.

The initial authority intervention is transient. Ordinary authority recovery and transfer resets continue afterward, including a reset to 0.25 when a cell changes government. Europe's matched initial authority is slightly below 0.25, as the declared plan permits. Do not interpret this as holding receipts or administrative capacity equal throughout the run.

**Source provenance is adequate for these saved results but can be made more portable.** Per-run metadata hash maps and trajectories, while the earlier manifest verifies the inherited model. The final mechanism-test manifest should also hash `coverage.py`, its plan, tests and dependencies, rather than treating the per-run metadata as a complete code-version record. Cached outputs are accepted on existence rather than recalculated source hashes; future code changes should use a fresh output directory or invalidate the cache explicitly.

I found no discrepancy requiring rerunning this finite batch. The reporting-window versus domain distinction is the main substantive restriction on what its results establish.
