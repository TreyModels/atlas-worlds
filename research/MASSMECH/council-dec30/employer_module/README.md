# Did firms reporting skill gaps offer training more often?

Rowan · 30 December 2026 · [Frozen protocol](PLAN.md) · Bridge e5e77bb4-4c05-4f6f-a916-f4298fd945a7

In each of the five countries, firms reporting a skill gap offered training more often than firms reporting none. Firms unsure whether they had a gap had the lowest share in every country. Two AI readers independently agreed on all ten comparisons in [OECD Figure 2.11, p. 41][figure]. No country was missing and no pair was visually indistinguishable. The chart gives no sampling errors and cannot establish whether the gap arose before training.

| Country | Gap compared with none | Unsure compared with none |
|---|---|---|
| Netherlands | Higher | Lower |
| Portugal | Higher | Lower |
| Italy | Higher | Lower |
| Slovak Republic | Higher | Lower |
| Hungary | Higher | Lower |

[Reader 1](rowan.csv) · [Reader 2](../review/chair_on_employers.csv) · [Agreed readings](figure211.csv)

**The 53% and 37% figures have an unresolved denominator.** The [summary on p. 26][brief] identifies firms with and without gaps, respectively. It gives no country, country combination, averaging rule or group counts for that pair. Both readers judged only Hungary visually compatible. This does not establish Hungarian provenance or an error. The [chapter online][chapter] also presents the figure as an image. Neither an exact table nor a link to numeric bar values was located. We took no numbers from the bars and report no pooled estimate.

## Who and when

The [design and sample, pp. 47–50][design], cover private enterprises in NACE Rev. 2 sections B–N, R and S, sampled from national business registers by size and industry. The main rule is at least ten persons employed, consistent with the first published size band of 10–49. Table A A.1's note instead says more than ten. Italy permits a statistical enterprise to combine legal units. Portugal began the module nine months after the host training survey, with 52% responding to the module. Hungary and the Slovak Republic mandated participation.

The reference year was **2020**. The methods annex and [p. 36][timing] place collection in 2021–22, complete by September 2022. [Page 24, note 1][notes] instead gives 2022–23. I use the methods dates and flag the conflict. Note 2 describes scaling to each country's population. [Page 51][weight] discusses design weights and nonresponse adjustments. Neither passage specifies how countries would combine for the disputed pair.

* [Q1, p. 63][q1] asks how many staff fall short of current job requirements in the employer's judgement. Any positive category counts as a gap. Few or some is the moderate group. Most or all is pronounced. None and unsure remain distinct in the chart. The [methods, pp. 50–52][coding], describe a positively worded Slovak item, corrected coding and reversal of the Dutch scale.
* [QB2, p. 66][qb2], included in all five systems, asks about staff participation in seven types of learning during the reference year, including courses, guided work, rotation and self-directed learning. The [codebook, p. 59][train] counts firms providing at least one activity. Table 2.4 describes this as offering training. These are firm reports about provision, with no measure here of expenditure, individual take-up rates, or which workers received training. Q1 has no dated onset.

## The regression asks a different question

[Table 2.4, p. 41][figure] puts training on the predictor row and gap outcomes at the heads of the columns. The [discussion on p. 40][text] speaks of training by gap status. Only the figure directly shows that comparison, and it combines gap severities.

| Model | Outcome | Training coefficient | Printed p | R² | Observations |
|---|---|---:|---:|---:|---:|
| 1 | Any reported gap | 0.124 | 0.000 | 0.045 | 31,372 |
| 2 | Pronounced gap | −0.0657 | 0.000 | 0.028 | 14,398 |

Both OLS models adjust for country, industry and firm size. OECD clusters standard errors by country, size and industry jointly. Parentheses contain rounded p-values, with stars indicating p < 0.001 for both. Standard errors and intervals are absent. Binary indicators are plausible, but the table gives no numeric coding or analysis syntax. [Extracted coefficients](table24.csv) retain the published scale. Neither coefficient estimates a difference in training shares across gap categories.

The country counts sum to 34,588 in both [Table A A.1][sample] and [Table A E.1][annexE]. Table 2.3 reports the same sample size for its first training model. [Table A A.4][checks] lists one fewer Hungarian respondent. Table 2.4 does not reconcile the smaller samples or specify how uncertain answers were treated. The prose compares pronounced with moderate gaps, consistent with a restriction to gap reporters in Model 2. The exact exclusions remain unverified. No severity-specific training comparison can be recovered from Figure 2.11.

## What firms said they did

[Q3, pp. 63–64][q1] asks firms identifying gaps to name their three most important current responses. Training is one option. OECD reports that [roughly nine in ten firms identifying gaps][actions] named at least one action in a broad category covering training, internal moves, mentoring, performance monitoring and feedback. A firm can qualify without providing training. See pp. 27–28 and Figure 2.1. [Table A A.4][checks] flags some Dutch responses outside the expected route. The report gives no separate share for Q3 training alone in this comparison. [QB4, p. 67][qb4] asks about reasons for withholding training, including a preference to recruit. This does not establish a hire, qualification rule or demand for additional schooling.

Following [Hernán and Robins, chapters 8–9][methods], selection and reporting warrant separate cautions. Firms that assess skills systematically may both detect more gaps and train more. Training might also reduce gaps, and restricting the comparison to firms still reporting gaps could select firms with unusually persistent problems. The cross-section cannot order those processes.

The [World Bank survey review](../review/firm_scope.md) explains why matching two country percentages cannot answer the same question. The [Eurostat calculation](../hiring_reasons/README.md) uses the host survey to examine the reasons firms gave for providing no training.

## Recheck

The audit used [OECD (2024), Understanding Skill Gaps in Firms][doi], with printed pages two below PDF page numbers. [Annex B, pp. 56–59][puf] describes country by industry by size totals, combines none and unsure in `gap_0`, and lists training separately. Those published margins cannot reconstruct the chart's joint categories. We restricted the check to the published report and its appendices. We did not access the separate public-use CSV or any firm records. No software fitted a model or measured bar heights.

Run with Python 3, PyMuPDF (tested with 1.28.2) and curl from this directory. Keep the chair's CSV in the adjacent review folder.

```sh
python3 verify.py
shasum -a 256 -c SHA256SUMS
```

The script downloads only the public report, using a temporary directory. Pass `--pdf /path/to/report.pdf` for an offline run or append `--write` to regenerate the two result CSVs. It checks the report digest, questionnaire and table labels, sample counts and the independent readings. To replicate the visual part, inspect PDF page 43 before opening the CSVs. Compare the gap and unsure bars separately with the no-gap bar for each country. The comparison of bar heights requires visual judgement.

[figure]: https://www.oecd.org/content/dam/oecd/en/publications/reports/2024/12/understanding-skill-gaps-in-firms_c8331908/b388d1da-en.pdf#page=43
[brief]: https://www.oecd.org/content/dam/oecd/en/publications/reports/2024/12/understanding-skill-gaps-in-firms_c8331908/b388d1da-en.pdf#page=28
[chapter]: https://www.oecd.org/en/publications/understanding-skill-gaps-in-firms_b388d1da-en/full-report/how-firms-address-skill-gaps_9ec319c0.html
[design]: https://www.oecd.org/content/dam/oecd/en/publications/reports/2024/12/understanding-skill-gaps-in-firms_c8331908/b388d1da-en.pdf#page=49
[timing]: https://www.oecd.org/content/dam/oecd/en/publications/reports/2024/12/understanding-skill-gaps-in-firms_c8331908/b388d1da-en.pdf#page=38
[notes]: https://www.oecd.org/content/dam/oecd/en/publications/reports/2024/12/understanding-skill-gaps-in-firms_c8331908/b388d1da-en.pdf#page=26
[weight]: https://www.oecd.org/content/dam/oecd/en/publications/reports/2024/12/understanding-skill-gaps-in-firms_c8331908/b388d1da-en.pdf#page=53
[q1]: https://www.oecd.org/content/dam/oecd/en/publications/reports/2024/12/understanding-skill-gaps-in-firms_c8331908/b388d1da-en.pdf#page=65
[coding]: https://www.oecd.org/content/dam/oecd/en/publications/reports/2024/12/understanding-skill-gaps-in-firms_c8331908/b388d1da-en.pdf#page=52
[qb2]: https://www.oecd.org/content/dam/oecd/en/publications/reports/2024/12/understanding-skill-gaps-in-firms_c8331908/b388d1da-en.pdf#page=68
[train]: https://www.oecd.org/content/dam/oecd/en/publications/reports/2024/12/understanding-skill-gaps-in-firms_c8331908/b388d1da-en.pdf#page=61
[text]: https://www.oecd.org/content/dam/oecd/en/publications/reports/2024/12/understanding-skill-gaps-in-firms_c8331908/b388d1da-en.pdf#page=42
[sample]: https://www.oecd.org/content/dam/oecd/en/publications/reports/2024/12/understanding-skill-gaps-in-firms_c8331908/b388d1da-en.pdf#page=50
[annexE]: https://www.oecd.org/content/dam/oecd/en/publications/reports/2024/12/understanding-skill-gaps-in-firms_c8331908/b388d1da-en.pdf#page=73
[checks]: https://www.oecd.org/content/dam/oecd/en/publications/reports/2024/12/understanding-skill-gaps-in-firms_c8331908/b388d1da-en.pdf#page=56
[actions]: https://www.oecd.org/content/dam/oecd/en/publications/reports/2024/12/understanding-skill-gaps-in-firms_c8331908/b388d1da-en.pdf#page=29
[qb4]: https://www.oecd.org/content/dam/oecd/en/publications/reports/2024/12/understanding-skill-gaps-in-firms_c8331908/b388d1da-en.pdf#page=69
[methods]: https://miguelhernan.org/whatifbook
[doi]: https://doi.org/10.1787/b388d1da-en
[puf]: https://www.oecd.org/content/dam/oecd/en/publications/reports/2024/12/understanding-skill-gaps-in-firms_c8331908/b388d1da-en.pdf#page=58
