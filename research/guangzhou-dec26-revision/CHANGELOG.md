# Guangzhou paper change log

This record covers the inequality paper (2026a), the technical companion (2026b) and the shadow-education paper (2026c). Dates below refer to manuscript and archive work. The papers cite survey and admissions data by their own dates.

The [experimental history](EXPERIMENTAL-HISTORY.md) follows the design, failed checks, alternative models and saved results from the first Guangzhou runs on 26 November.

## 26 December 2026

- Published the three papers together with their experimental history and replication files on the Guangzhou Explorer. The inequality paper states its placement estimate directly. The technical and shadow-education papers describe the reduced-model tests by their assumptions and outcomes. Earlier Explorer builds are accessible through the archive.

- Clarified the existing methods sections in both substantive papers. The inequality paper defines the citywide starting-ability group, the local resource ranks and the final placement measure together. The shadow-education paper explains how the score difference between tutoring buyers and nonbuyers is compared with the gain the model assigns to buyers. The companion describes the common model, calibration, sensitivity analyses and reproduction files.
- Removed draft chronology, reviewer commentary and language that assumed readers knew a previous paper. The companion retains model identifiers, verification limits and the distinction between prespecified comparisons and exploratory analyses. For example, the household-wealth check was motivated by the national income discrepancy and cannot serve as an independent confirmation.
- Added the Guangzhou school-family living arrangements and the like-for-like household-size comparison to the companion. Linked the inequality paper’s income note to that evidence. The sources, script and results for the family-income checks are in the [household evidence note](income-deciles/candidate-family-sources.md). The manuscript edits use the existing school simulation results.
- Reproduced the grouped-income calculations, fitted two alternative curves and reported their consequences for placement. The archive includes the income tables, source documentation, paired outcomes and the household-size sensitivity. [Income analysis](income-deciles/README.md) · [Repository change](https://github.com/TreyModels/atlas-worlds/commit/cf941baa)
- Edited the three papers to report the Anhui score comparison, migrant school access and fees, the starting-ability comparison and the tutoring calculations. The public archive includes the evidence used to check Yang’s survey estimate and the source scripts for the earlier calibration comparisons. [Four comparisons](README.md) · [Manuscript and calculation changes](https://github.com/TreyModels/atlas-worlds/commit/5f558143) · [Source scripts](https://github.com/TreyModels/atlas-worlds/commit/c2a0ff6b)

## Model development

One purchasing specification admitted 732 settings against three benchmarks. None also met the fourth benchmark for tutoring participation across wealth quartiles. That result prompted a change in the way purchasing depends on wealth. The main specification admits 342 of 20,480 settings under the four empirical ranges and the local-demand ceiling. The companion reports the failed specification as a calibration comparison.

A proposed full recalibration against the China Family Panel Studies would have redrawn 5,120 settings and refitted demand at each tutoring effect. It was deferred. The published exercise compares the national aggregates with the existing Guangzhou settings and distinguishes those comparisons from fitting targets. The technical companion gives the survey definitions, the uncertainty in the measures and the analyses readers can reproduce.
