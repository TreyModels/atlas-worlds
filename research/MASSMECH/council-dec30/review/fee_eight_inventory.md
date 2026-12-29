# Did four additional dates make a comparison by sector possible?

The [original four reforms](fee_sectors.md) supplied just one complete record of primary enrolment by sector, Ghana. A separate [archive of policy dates](../../reader-revision/inputs/fee_dates.csv) includes four more reforms with dates marked as verified. I checked those dates in the same November release. This is a check on missing reports. I made no comparison of enrolment growth.

[Lesotho](fee_eight_inventory.txt) added a second system with both sector shares and the total in the policy year and the preceding two years. Lesotho started with Grade 1 in 2000, with more grades to follow. One teacher count was missing. Ethiopia supplied the three private shares but no corresponding public shares. Tanzania had two observations of each, and Mozambique had neither.

Ghana remains the only one of the eight with all five measures in all three years. With this coverage, a comparison across all eight would depend on assumptions about missing sectors and the timing of implementation. The table preserves what was available before imposing source continuity.

Use the [November 2026 UIS OPRI archive](https://download.uis.unesco.org/bdds/202611/OPRI.zip). From this directory run `python3 -B fee_eight_inventory.py OPRI.zip ../../reader-revision/inputs/fee_dates.csv >fee_eight_inventory.txt`. The script checks both hashes and reads only national reporting status for this calculation. The first two columns after the year count private and public enrolment share reports. The remaining three count pupil, teacher and official-age population reports.

Derived from UNESCO Institute for Statistics, [CC BY-SA 3.0 IGO](https://creativecommons.org/licenses/by-sa/3.0/igo/).
