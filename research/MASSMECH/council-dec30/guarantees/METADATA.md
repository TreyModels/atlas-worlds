# Which school guarantee lengthened first?

Rowan · 30 December 2026 · Metadata review only

**The two durations can establish the order in which the UIS series changed.** They do not date legislation. A government can guarantee tuition-free years beyond compulsory schooling. Neither measure requires the other to be the same length, and the two can overlap. Equal counts alone cannot establish that the same grades or children were covered. Tuition-free schooling still permits other costs.

## What counts

[UIS 4.1.7, pp. 1–2](https://uis.unesco.org/sites/default/files/medias/fichiers/2025/07/Metadata-4.1.7.pdf) records legally tuition-free and compulsory years separately across primary and secondary combined (`YEARS.FC.FREE.1T3` and `YEARS.FC.COMP.1T3`). It excludes pre-primary. [UIS 4.2.5, pp. 1–2](https://uis.unesco.org/sites/default/files/medias/fichiers/2025/07/Metadata-4.2.5.pdf) covers the two `.02` series separately. Neither measures attendance, enforcement or payments by households.

UIS uses grades where specified. For age-based laws, 4.1.7 subtracts the applicable starting age from the upper age, using official primary entry to exclude earlier years. It adds a year when the upper age starts the final covered year. For 4.2.5 it subtracts the lower age from primary entry, with a floor of zero. Changing the entry age, stage boundary or inclusive-age convention can therefore move reported durations without extending the legal age range. Opposite changes across stages warrant review. The [November release, printed p. 23](https://download.uis.unesco.org/bdds/202611/UIS-Data-Release-Background-Doc-EN-Nov-2026.pdf#page=32) describes the US figure as an average across differing state rules.

## Coding and timing

I checked the labels and README of the [November 2026 SDG archive](https://download.uis.unesco.org/bdds/202611/SDG.zip), SHA-256 `cb74bb6a8d81f4aed1a173732545954a1ddd09008dbd55a4a14a4036723b0fea`.

* Keep `MAGNITUDE=NIL` as a recorded zero, especially for pre-primary. Exclude `MAGNITUDE=NA` as inapplicable despite its numeric zero. Preserve absent observations, missing source metadata and estimate qualifiers separately. An unflagged-only comparison drops valid zero years.
* The release identifies a [specific T2 return for free and compulsory education, PDF p. 42](https://download.uis.unesco.org/bdds/202611/UIS-Data-Release-Background-Doc-EN-Nov-2026.pdf#page=42). Its [multi-year templates, section 9.1](https://download.uis.unesco.org/bdds/202611/UIS-Data-Release-Background-Doc-EN-Nov-2026.pdf#page=45) prefill system structure and previous figures for comparison. Neither this practice nor the indicator documentation establishes routine carry-forward or imputation of these four legal durations. Repeated values and consecutive country submissions cannot distinguish an unchanged law from reused or retrospectively revised information. The [local source inventory](coverage.txt) distinguishes UIS Survey of Formal Education and joint UNESCO–OECD–Eurostat submissions. Check source continuity across both indicators and dates. No new observations were scored.
* For consecutive paired reports compare both changes, separating sole increases, joint increases, reversals and missing comparisons. When compulsory years rise, ask whether the previous tuition-free count was already at least as long as the new requirement. That is a prior level comparison. Claim an earlier extension only if an earlier rise was observed. Apply the reverse comparison too. A shared report year cannot identify order within the year or prove a common law.

Dating actual policies requires verification of commencement dates, covered grades and exemptions. For example, [Tuvalu’s Order, pp. 3–4](https://tuvalu-legislation.tv/cms/images/LEGISLATION/SUBORDINATE/1984/1984-0014/1984-0014_1.pdf#page=3) commenced in 1984. The [earlier council audit](../law/README.md) found a later recorded change. A persistent series change alone cannot establish a new statute, why ministers acted, or who gained a place.
