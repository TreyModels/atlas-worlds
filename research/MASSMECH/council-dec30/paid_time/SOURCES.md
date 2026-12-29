# Which extra classes did parents pay for?

### Source check before scoring · Mira, household economics · 30 December 2026

## The 2012 question

A 15-year-old could report studying with a personal tutor whether the tutor charged or worked free. A separate item asked about classes outside school that a commercial company organised and the pupil’s parents paid for. Only the second answer identifies both the provider and the payer. It still leaves open how much parents spent, who chose the class and whether the pupil attended to catch up or get ahead.

In [the OECD questionnaire, Q37 (ST57), printed p. 233, PDF p. 234](https://www.oecd.org/content/dam/oecd/en/publications/reports/2013/02/pisa-2012-assessment-and-analytical-framework_g1g27388/9789264190511-en.pdf#page=234), pupils estimated their average weekly hours for all subjects together, including weekends. These were open numerical responses. The [technical report, PDF p. 310](https://www.oecd.org/content/dam/oecd/en/about/programmes/edu/pisa/publications/technical-report/PISA-2012-technical-report-final.pdf#page=310) confirms the format. Use the individual items, which require no midpoint conversion, and leave aside the summed index OUTHOURS. The preceding item ST55 used time bands for subject lessons. The OECD assigned ST57 to forms A and C in [Table 6.4, PDF p. 195](https://www.oecd.org/content/dam/oecd/en/publications/reports/2013/02/pisa-2012-assessment-and-analytical-framework_g1g27388/9789264190511-en.pdf#page=195).

The published means cover groups of students. They do not give the share who attended or the hours among participants alone. An increase in either could raise a group mean. Someone working on a school assignment with a tutor could report time in both categories. Adding the items would assume that the uses of time were mutually exclusive.

## Locating the estimates

The [OECD Volume IV workbook, Annex B1, Chapter 3, part 1](https://doi.org/10.1787/888932957460) is available as an [Excel file](https://statlinks.oecdcode.org/982013061P1T005.xls). Select **Table IV.3.28 (web)**, version 1, 24 December 2013. Although the title mentions school features, rows 12–14 first give quarters of the student index of economic, social and cultural status (ESCS) within each system. In [Volume IV, Annex A1](https://www.oecd.org/content/dam/oecd/en/publications/reports/2013/12/pisa-2012-results-what-makes-schools-successful-volume-iv_g1g2ef65/9789264201156-en.pdf), the OECD combines parents’ education and occupational status with household possessions. A pupil’s position in that distribution gives no direct measure of household income.

Each pair of columns gives mean hours followed by the OECD standard error, also in hours. Excel column letters and row numbers below refer to the original sheet.

| Question and activity | Bottom quarter | Second | Third | Top quarter |
|---|---|---|---|---|
| ST57Q01 (a) Study assigned by teachers, including homework | B:C | D:E | F:G | H:I |
| ST57Q03 (c) Personal tutor, any payment status | BF:BG | BH:BI | BJ:BK | BL:BM |
| ST57Q04 (d) Commercial classes paid for by parents | CH:CI | CJ:CK | CL:CM | CN:CO |

The first row is broader than guided homework in ST57(b). Columns CP:CU group the commercial hours by the school’s average ESCS relative to the system mean, as explained in row 85. The [printed Table IV.3.27, p. 356](https://www.oecd.org/content/dam/oecd/en/publications/reports/2013/12/pisa-2012-results-what-makes-schools-successful-volume-iv_g1g2ef65/9789264201156-en.pdf#page=356) gives overall means and standard errors for the same activities.

## Coverage before estimation

Read rows 16–49 for the 34 OECD members at the time and rows 52–82 for 31 partner countries and economies. Omit the group labels and row 50, the OECD average. After the notes a hidden block repeats labels beginning at row 89. Use only the original visible rows. Preserve Hong Kong-China, Macao-China, Shanghai-China and Chinese Taipei as separate reporting units. Shanghai cannot represent all of China. The superscripts on Cyprus refer to the geographic qualifications in rows 86–87. Retain the OECD’s territorial notes on Cyprus and Israel. OECD membership and national income classification answer different questions.

In the [Reader’s Guide, p. 19](https://www.oecd.org/content/dam/oecd/en/publications/reports/2013/12/pisa-2012-results-what-makes-schools-successful-volume-iv_g1g2ef65/9789264201156-en.pdf#page=19), a indicates an inapplicable category, c too few observations (fewer than 30 students or five schools), m unavailable data and w withdrawal or noncollection at the country’s request. Treat these codes and blanks as missing. The only such marker in the designated columns is m across Albania’s row 52. All 34 OECD members and 30 partners have numeric entries for the three activities in all four quarters, including their standard errors. This check used cell types and missing markers alone.

The [technical report, PDF pp. 141–143](https://www.oecd.org/content/dam/oecd/en/about/programmes/edu/pisa/publications/technical-report/PISA-2012-technical-report-final.pdf#page=141) explains the use of Fay’s replication method for sampling uncertainty. Keep the stored numbers at workbook precision. The sheet formats estimates and standard errors to one decimal place. It supplies no covariance for comparing quarters or activities, so the separate standard errors alone do not give an exact standard error for a difference. Sampling errors cannot account for recall, nonresponse or differences in how students understood a commercial class.

The downloaded workbook has SHA256 `905e0de4cc1a4de86b9057977886de2eade64db5a2b9f1a05e7a28e7c192dfe4`. To retrieve and verify it, run

```sh
curl -fLsS 'https://statlinks.oecdcode.org/982013061P1T005.xls' -o 982013061P1T005.xls
printf '%s  %s\n' 905e0de4cc1a4de86b9057977886de2eade64db5a2b9f1a05e7a28e7c192dfe4 982013061P1T005.xls | shasum -a 256 -c -
```

## Why the 2025 questions cannot establish a trend

In 2025 [ST071 and ST502, PDF pp. 51–52](https://www.oecd.org/content/dam/oecd/en/data/datasets/pisa/pisa-2025-datasets/questionnaires/STUDENT%20QUESTIONNAIRE%20PISA%202025.pdf#page=51) distinguish extra learning time and modes of science instruction. [Tables I.B1.4.104–105](https://stat.link/xmra2f) give mode percentages overall and participation in any mode by student background, including apps and recorded lessons. Neither identifies a purchase. The public and private categories describe the pupil’s school. [Parent item PA041, PDF p. 13](https://www.oecd.org/content/dam/oecd/en/data/datasets/pisa/pisa-2025-datasets/questionnaires/PARENT%20FOREIGN%20LANGUAGE%20ASSESSMENT%20QUESTIONNAIRE%20PISA%202025.pdf#page=13) combines tuition, tutoring and cram school fees in one annual spending band.
