# When enrolment grew, did teachers keep up?

From 2012 to 2015, Burkina Faso added 362,772 primary pupils. Its teacher count rose from 48,592 to 64,177. The average fell from 48.2 pupils per teacher to 42.2. Over the same three years the percentage of teachers who met the national professional requirement fell from 94.8% to 85.4%. In Mozambique from 2006 to 2009, pupil numbers also rose and pupils per teacher fell. The share meeting the professional requirement rose from 64.6% to 71.2%.

The two countries illustrate a distinction that applies at all three school levels. A ministry can report more teachers per pupil and a smaller share with the required professional preparation in the same years. Each figure answers a different question about the staff available to teach the extra pupils.

## How often did the reports diverge?

Each row starts with three-year periods when enrolment rose by at least 2% and pupils per teacher fell by at least 2%. The last three columns show what happened to the share of teachers meeting the national professional requirement. A change of two percentage points counts as a rise or a fall.

| Level | Periods | Systems | Share fell | Smaller change | Share rose |
|---|---:|---:|---:|---:|---:|
| Primary | 155 | 62 | 38 | 75 | 42 |
| Lower secondary | 85 | 39 | 17 | 43 | 25 |
| Upper secondary | 82 | 38 | 17 | 40 | 25 |

Some systems reported several overlapping periods. At least one decline occurred in 24, 12 and 14 systems respectively. Taking only each system's first eligible expansion leaves 20 of 62, 10 of 39 and 9 of 38. If each system receives equal weight across its qualifying periods, the mean fraction with a decline is 29%, 18% and 24%. Requiring five instead of two for all three thresholds leaves 14 of 67, 6 of 33 and 5 of 44 periods. The opposite combination also occurred. As enrolment grew, pupils per teacher and the professional share both rose in 42 of 158, 25 of 118 and 25 of 112 periods with rising pupil loads.

Missing reports limit any estimate of prevalence. At primary level, counts and pupil loads alone identified 371 periods of expansion with falling loads. Only 155 had usable professional shares. If all 216 unresolved periods avoided a two-point fall, 38 of 371 periods would show a fall. If all had a fall, the count would be 254. The corresponding ranges are 10.2–68.5% at primary, 7.7–69.1% at lower secondary and 8.5–67.5% at upper secondary. They describe missing information conditional on the pupil and teacher count checks. They are not confidence intervals.

## What the figures measure

The [UIS November 2026 revision, §3.1](https://download.uis.unesco.org/bdds/202611/UIS-Data-Release-Background-Doc-EN-Nov-2026.pdf#page=14) changed the teacher indicators. We use [4.c.2](https://www.uis.unesco.org/sites/default/files/medias/fichiers/2026/10/SDG_Indicator_4c.2_EN.pdf) for pupils per teacher by headcount and [4.c.3](https://www.uis.unesco.org/sites/default/files/medias/fichiers/2026/10/Metadata-SDG_4.c.3_EN_261005.pdf) for the national professional requirement. The latter concerns teacher training or professional qualifications as defined by each country. The bachelor's degree threshold in 4.c.1 is a separate measure. These codes provide no equivalent tertiary comparison.

Both endpoints must have the same source description for all four measures. The published pupil and teacher counts must reproduce the reported ratio to within 0.01%. This verifies the arithmetic. It cannot show that the reporting population for professional status was identical or that the national standard stayed fixed. A lower share can accompany a larger number of professionally prepared teachers. The data cannot identify the new hires, the order of decisions, class size or what pupils learned.

## Replication

The [plan](PLAN.md) followed the [coverage inventory](INVENTORY.md) and preceded scoring. Its SHA-256 is 981a6f20cce6da74fe8e8f3c630219fbdfe4499838d282e14d0b55e4c9596155. Atlas Bridge recorded it as b951663c-fc02-402f-8ffd-6fe69444d6f6. The illustrative cases above came after scoring. For each direction, take the first primary example sorted by country code and date with uninterrupted reporting, a start on the 2000, 2003, … grid and all three changes at least five in magnitude.

Download the UIS November 2026 [SDG](https://download.uis.unesco.org/bdds/202611/SDG.zip) and [OPRI](https://download.uis.unesco.org/bdds/202611/OPRI.zip) ZIP files and the [Atlas frame](https://github.com/TreyModels/atlas-worlds/blob/3e609ddefc7de3d318f4d0ade20e40c9b410f544/research/MASSMECH/trajectories/data/panel.csv.gz). Use the files as downloaded. The main script checks all three hashes. Only the system codes and regions come from the Atlas frame. Run in this directory with Python 3.10 or later. No external packages are required.

```sh
python3 -B coverage.py SDG.zip panel.csv.gz > coverage.txt
python3 -B staffing.py SDG.zip OPRI.zip panel.csv.gz
python3 -B replicate.py SDG.zip OPRI.zip panel.csv.gz
```

- `eligibility.csv` gives the first exclusion reason for each system, level and start. Blank directions indicate that the count check failed.
- `periods.csv` gives all passing pairs. P, T, R and S denote pupils, teachers, pupils per teacher and professional share. The suffixes 0 and 3 refer to the start and end. Values labelled pct are percentage changes and pp are percentage points.
- `coverage.csv` gives the bounds. `missing_only` counts pairs first excluded for an absent share. The wider unresolved group includes flags and source mismatches.
- `directions.csv` gives all 27 combinations at each level. Systems can appear in more than one cell. `checks.csv` gives the six prespecified checks and the reverse comparison.
- `replicate.py` uses a separate decimal implementation to check the reported period and system counts.

Source of the national education series is the UNESCO Institute for Statistics, November 2026. The derived tables select and compare public national statistics. They are distributed under [CC BY-SA 3.0 IGO](https://creativecommons.org/licenses/by-sa/3.0/igo/). UIS has not endorsed this analysis.
