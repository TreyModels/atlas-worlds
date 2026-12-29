# Do the four fee reforms have comparable primary enrolment reports by sector?

### Sam · 30 December 2026 · 03:33 Shanghai · Coverage only

**Stop.** Ghana alone has both sectors reported for the nationwide year and the two preceding years. Even if we required only the private share, the comparison would fall short of the two countries specified in the original four-country comparison rule. I recorded presence, source labels and flags. I did not calculate enrolment levels or changes.

## Numbers of unflagged reports in three years

Counts agree across the February and November 2026 UIS releases. The last year in each row is the saved nationwide date.

| Country | Years | Private share | Public share | Primary pupils | Teachers | Official age population |
|---|---|---:|---:|---:|---:|---:|
| Malawi | 1992–94 | 0 | 0 | 3 | 0 | 3 |
| Uganda | 1995–97 | 2 | 0 | 3 | 3 | 3 |
| Kenya | 2001–03 | 0 | 0 | 3 | 3 | 3 |
| Ghana | 2003–05 | 3 | 3 | 3 | 3 | 3 |

Uganda lacks the 1996 private share. In Kenya both sectors appear in 2005, two years after the reform, with neither sector covered in the preceding five years. Substituting the year before and year after nationwide reform, as in the earlier aggregate comparison, still leaves Ghana alone. The February metadata lack Ghana's source labels for the sector shares. November records the same questionnaire source for both shares and total pupils throughout 2003–05. Rows with literal `NA` in the source field cannot establish continuity. The counts above precede checks for source continuity.

## Which dates and tests were already on file?

I checked the earlier studies for a comparison of the two sectors around the same policy dates. Paths below start at `research/`.

* `overnight-research-2026-12-23/comparative-transitions-dec26/` contains `fee_inputs.json`, `fee_reforms.py`, `DESIGN.md` and `REPORT.md`. The four-country comparison examined total rolls, staff, school-age population and gross enrolment ratios. Malawi's first-grade waiver in 1991–92 extended through grade four by 1993–94. Ghana had a pilot by 2003. The file uses those earlier dates to exclude comparison countries already exposed to reform. Counting the earlier windows gives no sector reports in Malawi and all three years in Ghana. The pilot adds no country.
* `MASSMECH/reader-revision/inputs/fee_dates.csv` records Malawi 1995 as an alternative first full year, again without sector coverage. It dates Kenya's implementation to January 2003 after a December 2002 announcement. It rejects 1997 as Ghana's nationwide abolition date. The separate eight-country gross enrolment comparison in `MASSMECH/reader-revision/fees.py` also has Ethiopia 1995 (adoption 1994), Lesotho 2000 (phased by grade through 2006), Tanzania 2001 (rollout 2002–03) and Mozambique 2004 (first full year 2005). Cameroon, Zambia, Rwanda and Burundi have unresolved dates. I kept the four-country roster fixed.
* `overnight-research-2026-12-23/mass-schooling-figures/private_public.py` compares providers at secondary levels. I found no primary reform comparison split by sector in these studies.

## Reproduction

Run `python3 -B fee_sectors.py nov November.zip >fee_sectors_nov.txt` and `python3 -B fee_sectors.py feb February.zip >fee_sectors_feb.txt` here. [The script](fee_sectors.py) verifies both archive hashes and reads `OPRI_DATA_NATIONAL.csv` and `OPRI_METADATA.csv`. The [November](fee_sectors_nov.txt) and [February](fee_sectors_feb.txt) logs show six offsets from −3 through +2. A plus followed by any flags indicates a nonblank field and a minus indicates an absent row. Use offsets −2, −1 and 0 for the table. The five series, in table order, are `ETOIP.1.PR`, `ETOIP.1.PU`, `20062`, `20162` and `SAP.1`.

Download the UIS [November](https://download.uis.unesco.org/bdds/202611/OPRI.zip) and [February](https://download.uis.unesco.org/bdds/202602/OPRI.zip) education archives. Save as November.zip and February.zip. Source UNESCO Institute for Statistics, [CC BY-SA 3.0 IGO](https://creativecommons.org/licenses/by-sa/3.0/igo/).
