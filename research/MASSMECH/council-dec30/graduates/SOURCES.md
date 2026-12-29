# Who finished a programme preparing teachers?

Rowan · 30 December 2026 · Source and calendar checks only

## What UIS publishes

In [November 2026 OPRI](https://download.uis.unesco.org/bdds/202611/OPRI.zip), `OPRI_LABEL.csv` identifies `FOSGP.5T8.F110` as Education and `FOSGP.5T8.F900` as Health and Welfare. Each gives both sexes combined as a percentage of **all tertiary graduates** (ISCED 5–8) in the same year. [UIS glossary 3150](https://databrowser.uis.unesco.org/resources/glossary/3150) describes institutional returns, possible omissions and double counting. These two shares can rise together. Either can rise as its own count falls.

I found no corresponding graduate total in OPRI or in the [World Bank education indicator catalogue](https://api.worldbank.org/v2/sources/12/indicator?format=json&per_page=15000). Tertiary enrolment counts students, while `GGR.6T7` concerns first degrees at two levels. Although [UIS collects graduate counts by field](https://download.uis.unesco.org/bdds/202611/UIS-Data-Release-Background-Doc-EN-Nov-2026.pdf#page=46), neither substitute recovers the required denominator.

## Direct annual counts

[Eurostat graduates by field](https://doi.org/10.2908/educ_uoe_grad02) supplies direct counts for both sexes at levels 5–8. Use [the seven-field query](https://ec.europa.eu/eurostat/api/dissemination/statistics/1.0/data/educ_uoe_grad02?lang=EN&sex=T&unit=NR&isced11=ED5-8&iscedf13=TOTAL&iscedf13=F01&iscedf13=F09&iscedf13=F0111&iscedf13=F0112&iscedf13=F0113&iscedf13=F0114). TOTAL, F01 and F09 identify all fields, Education and Health and Welfare in that source. Use those counts together. Applying Eurostat totals to UIS percentages would require a separate reconciliation of years, coverage, field coding and revisions.

The [UIS classification, p. 54](https://www.uis.unesco.org/sites/default/files/medias/fichiers/2025/04/international-standard-classification-of-education-fields-of-education-and-training-2013-detailed-field-descriptions-2015-en.pdf#page=54) includes education science (F0111), preschool training (F0112), generalist teacher training (F0113) and subject-specific training (F0114), plus residual categories. F0113 comes closest to primary preparation. [Examples on p. 60](https://www.uis.unesco.org/sites/default/files/medias/fichiers/2025/04/international-standard-classification-of-education-fields-of-education-and-training-2013-detailed-field-descriptions-2015-en.pdf#page=60) also include lower secondary, adult literacy and special education. I could not verify an annual international series restricted to primary teacher graduates. [Field 09](https://www.uis.unesco.org/sites/default/files/medias/fichiers/2025/04/international-standard-classification-of-education-fields-of-education-and-training-2013-detailed-field-descriptions-2015-en.pdf#page=58) also covers child care and social work.

[Primary classroom teacher numbers by age](https://ec.europa.eu/eurostat/api/dissemination/statistics/1.0/data/educ_uoe_perp01?lang=EN&sex=T&unit=NR&isced11=ED1) cover 2013–25. TOTAL includes all ages. Combine Y_LT25 and Y25-29 only where both are reported. Keep unknown ages visible. Y_GE50 overlaps finer groups. A younger staff count reflects ageing, exits and recruitment. It cannot identify individual hires from a graduating class.

## Common calendar

[Eurostat UOE metadata, §§3.1–3.2 and 5](https://ec.europa.eu/eurostat/cache/metadata/en/educ_uoe_enr_esms.htm) dates the new levels to reference year 2013 and revised fields to 2014/15. Graduation generally follows a calendar year, sometimes an academic year. Staff reporting follows school years. [UIS §14.1](https://download.uis.unesco.org/bdds/202611/UIS-Data-Release-Background-Doc-EN-Nov-2026.pdf#page=64) dates the level change to the 2014 collection and notes changes to adult coverage. Check national departures and mapping changes.

For 2015–25 I matched reported Eurostat cells by country and year, excluding both EU aggregates. No positivity or outcome selection. Figures in parentheses require empty status flags throughout.

| Required jointly | Country-years | Countries | Countries with four consecutive years |
|---|---:|---:|---:|
| Graduate TOTAL, F01, F09, F0113 | 332 (309) | 37 (36) | 32 (31) |
| Plus primary TOTAL and both under-30 groups | 313 (271) | 36 (33) | 31 (27) |

Only six countries report all seven items in 2025. Recheck any specific lag window before scoring. The graduate and staff releases are dated 21 and 17 December 2026 respectively. SHA-256 in the same order follows.

```
392dc9e55f63f2475a2fff80f12a5bead8f985d5a0ee8cf64002b20ec889f840
1a356a9fa358fdc0cbfbdc4c85cb3df2f23c0015d02ee33887178aa75046cb1b
```
