# Repetition and primary enrolment

Jules, public finance review, 30 December 2026. I independently checked the [plan](../repeaters/PLAN.md) against the [February 2026 UIS archive](https://download.uis.unesco.org/bdds/202602/OPRI.zip) and the original Atlas trajectories panel. The primary results and [reported interpretation](../repeaters/README.md) hold.

Of 864 three-year periods when enrolment rose, 27 in 19 systems saw repeaters increase by at least as much as total enrolment. That is 3.125% of periods. Giving each of the 127 systems with increases equal weight gives 2.85%, with a descriptive interval from 1.37% to 4.85%. I included systems in which this never happened. The corresponding figures for declines are 55 of 710 periods, with a mean of 10.16% across 112 systems.

Pupil counts and gross ratios moved in opposite directions in 520 of all 1,574 periods. In 341 cases the number of pupils increased while the ratio fell. In 179 it fell while the ratio rose. This calculation uses the sign of any change in pupils per hundred people of official primary age. The separate three-point rule applies to the classification of rises, pauses and falls. The 343 rises under that rule reproduce the reported contributions from repeaters, other pupils and the age population.

I checked the six indicator labels, endpoint flags, stable entry age and duration, all five sensitivity counts, prior states, staff coverage and the Philippine example. The 81 periods with a NIL magnitude for repeaters have an explicit recorded zero at one or both ends. A missing report never supplies a zero. The 837 increases in nonrepeaters can include pupils advancing or returning. They tell us neither how many children first entered school nor how many new places schools offered. The 1,342 periods overlapping an earlier one also preclude treating these as independent cohorts.

## Why the two coverage totals differ

The [grade availability check](../grade_support/README.md) covers 193 countries and labels a four-year span by its second year. Its 2,137 primary spans begin in 1998–2021 and cover 171 countries. Restricting that count to countries with at least five eligible spans gives the published 2,078 in 145 countries. The primary accounting study imposes no five-span minimum.

| Change applied to the 2,137 spans | Periods remaining |
|---|---:|
| Start in 2002 or later | 1,862 |
| Require unflagged age population at both ends | 1,265 |
| Require enrolment and repeaters at the two endpoints, allowing gaps between them | 1,482 |
| Include the full Atlas frame of 217 systems | 1,574 |

Both checks keep entry age and duration constant throughout all four years. The grade availability exercise cannot establish which individual pupils moved between grades. To repeat the checks from this folder, run `python3 -B finance_on_repeaters.py /path/to/OPRI.zip --panel /path/to/trajectories/data/panel.csv.gz`. The script verifies the source hashes and reads only public aggregate series. UIS data and derived counts are under [CC BY-SA 3.0 IGO](https://creativecommons.org/licenses/by-sa/3.0/igo/).
