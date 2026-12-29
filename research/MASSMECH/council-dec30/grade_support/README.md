# How many pupils are repeating a grade?

### Rowan · 30 December 2026 · Coverage only

A pupil who has enrolled for the second time in grade six counts as a sixth grader and as a repeater. The [February 2026 UIS OPRI release](https://download.uis.unesco.org/bdds/202602/OPRI.zip) gives us the number of primary pupils repeating grade six, but no corresponding count of all pupils in grade six. Grades in [the labels](results/labels.csv) refer to grades within a level. Grade one of general lower secondary is the seventh year of school only where primary lasts six years. Official entrance age is an age, with no count attending that grade.

Sam and I independently checked the OPRI labels. The archive reports repeaters in primary grades 1–7 and lower secondary general grades 1–6, with separate unknown-grade categories. The older [UNdata primary grade 6](https://data.un.org/Data.aspx?d=UNESCO&f=series%3AE_1_G6&q=enrolment) and [grade 7](https://data.un.org/Data.aspx?d=UNESCO&f=series%3AE_1_G7&q=enrolment) pages describe the right kind of count within primary. The grade 6 download returned a portal page. I could not establish a common grade 6–9 series. Its coverage remains unknown. No entrants, grade populations or enrolments were reconstructed.

## Where the numerator and denominator agree

For primary, 21516 counts repeaters in all grades and 20062 counts all pupils enrolled. Both cover both sexes. Their same-year ratio measures the [share of pupils repeating a grade](https://databank.worldbank.org/metadataglossary/world-development-indicators/series/SE.PRM.REPT.ZS). The [UIS repetition rate](https://www.uis.unesco.org/sites/default/files/medias/fichiers/2025/07/Repetition_rate_by_grade_final.pdf) instead relates repeaters to earlier enrolment. Subtracting repeaters from current rolls would still leave children advancing from other grades among the remainder.

Lower secondary 41940 covers general programmes alone. Total enrolment 20064 includes other programmes. [Programme shares](https://databrowser.uis.unesco.org/resources/glossary/3149) allow a sensitivity check. Among 1,836 otherwise valid country-years reporting 100% general enrolment, only 70 also explicitly reported zero vocational enrolment. Brunei in 2020 reported 100% general and 2.7623% vocational. I excluded this conflicting record from the restricted samples. The remaining 1,765 lacked an unflagged vocational value. A missing vocational report does not establish absence. No upper secondary repeater count was available.

| Four consecutive years | Countries with ≥5 origins | Regions | Origins in those countries |
|---|---:|---:|---:|
| Primary | 145 | 6 | 2,078 |
| Primary, positive repeater counts | 140 | 6 | 1,957 |
| Primary, identical source throughout | 130 | 6 | 1,682 |
| Primary, positive and identical source | 126 | 6 | 1,584 |
| Lower, 100% general without conflict | 77 | 6 | 888 |
| Lower, also explicit zero vocational | 0 | 0 | 0 |
| Primary and lower, 100% general without conflict | 74 | 6 | 825 |

Only six countries had any four-year window under the explicit zero requirement, with 14 windows between them. Primary clears the proposed 30-country, three-region, five-origin threshold. The lower comparison needs a qualification about programme coverage. Neither result establishes movement of a particular cohort.

## Scope and replication

Use the 193 codes retained from the pinned Atlas geography after the 24 listed exclusions in coverage.py. The region is the Atlas region. Require unflagged records from t−1 through t+2 at origins 1999 through 2022, positive enrolment and a repeater count between zero and enrolment. A recorded NIL is zero. Exclude UIS and national estimates. Require constant official entrance age and theoretical duration over those four years. The same-source check requires matching repeater and enrolment source strings within each year. The constant-source check also requires one string throughout. Neither proves that definitions were unchanged. The four dates support the three adjacent changes without any timing calculation. Windows overlap.

[Summary](results/support.csv) · [Calendar](results/calendar.csv) · [Country windows](results/countries.csv) · [Annual coverage](results/annual.csv) · [Flags](results/flags.csv). Rows ending in pair omit structure and programme checks and are diagnostic only. The including_conflicts row shows the uncorrected 100% general screen. Joint rows require both levels to clear their checks on the same dates.

Run python3 -B coverage.py with Python 3.10 or later and the standard library. Supply --archive FILE and --panel FILE for local copies of the February 2026 OPRI zip and Atlas trajectories/data/panel.csv.gz at commit 3e609ddefc7de3d318f4d0ade20e40c9b410f544. Otherwise the program retrieves and hashes them. Run python3 -B verify.py FILE with the OPRI archive to check the published primary windows and all table totals. inspect_meta.py FILE prints the metadata inventory. Source attribution belongs to UNESCO Institute for Statistics, Other Policy Relevant Indicators, February 2026. The archive itself remains outside this folder.
