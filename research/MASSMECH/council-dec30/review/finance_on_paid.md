# What did the pupils report about payment?

Jules, independent arithmetic review, 30 December 2026. The [plan](../paid_lessons/PLAN.md) asks what follows if the distribution of payment among reported recipients applies to pupils identified as receiving extra lessons. The multiplication below depends on that assumption. Neither published margin alone tells us what proportion of all pupils received paid lessons.

Passos (2009, printed pp. 113, 118, 193–194) describes a Grade 6 population in registered mainstream primary schools and weighted comparisons. Footnote 12 leaves missing data unresolved. I checked Table 7.10 visually against Onsomu, Nzomo and Obiero, *The SACMEQ II Project in Kenya*, Tables 3.17–3.18, printed pp. 172–173. All eight Kenyan figures agree. On p. 194 Passos describes payment among recipients. The last sentence on Mauritius appears to invert the wording. The table puts 1.3% under unknown payment.

The Kenyan appendix on printed p. 103 assigns participation and payment to separate questions. The [public coding instructions](https://catalog.ihsn.org/catalog/4714/download/59480) in IMPUTATION PQ31.SPS, lines 5 and 13–15, classify pupils as recipients if they gave a positive response for any subject. Missing subject answers do not count as positive. IMPUTATION PQ32.SPS, lines 13–23 and 32–35, puts missing or inconsistent answers from coded recipients in the unknown payment category and excludes nonrecipients. If Passos used these rules, the two questions have a common definition of a recipient and the unknown category can include skipped answers. The syntax concerns Tables 8.3 and 8.3(b). It does not establish the precise treatment of every response or weight in Table 7.10. The extra missing fractions below are hypothetical omissions beyond the three reported categories.

## Independent check

I intersected each edge of the box formed by the three payment intervals with the plane on which they sum to 100%. At every resulting vertex I evaluated both endpoints of participation and allowed none or all of each unknown and unobserved group to have paid. These endpoints give the extrema since each expression is linear in each of those choices with the others fixed. All 14 systems had feasible payment distributions after rounding. I kept Tanzania and Zanzibar separate.

| Uncertainty allowed | Additional omissions | Same order | Reverse order | Undecided |
|---|---:|---:|---:|---:|
| Sampling, rounding and unknown payment | 0% | 19 | 0 | 72 |
| Same | 10% | 13 | 0 | 78 |
| Same | 25% | 9 | 0 | 82 |
| Rounding and unknown payment | 0% | 46 | 2 | 43 |
| Same | 10% | 34 | 1 | 56 |
| Same | 25% | 21 | 0 | 70 |

Kenya and Mauritius reversed order under rounding alone with unknown payments free, as did Mozambique and Zambia. Only the first reversal remained at 10% additional omissions. Once sampling uncertainty entered, the intervals for participation overlapped for Kenya and Mauritius. No reversal survived the full comparison. The 72 undecided pairs leave little basis for inferring that extra lessons rank systems by paid participation.

## The 56 simultaneous marginal intervals

All figures are percentages. Before imposing the payment identity I used each estimate plus or minus 0.05 + 3.32227792 × (SE + 0.005) percentage points, clipped at zero and 100. These approximate normal intervals use a two-sided Bonferroni adjustment for 56 margins. Their joint coverage depends on the adequacy of each survey approximation. I used unrounded bounds throughout.

| System | Any lessons | Paid among recipients | No payment | Unknown |
|---|---:|---:|---:|---:|
| Botswana | 44.93–61.47 | 10.61–18.79 | 54.46–68.34 | 18.52–29.28 |
| Kenya | 81.29–94.11 | 49.03–66.77 | 24.79–41.21 | 5.54–12.66 |
| Lesotho | 38.70–59.90 | 21.66–38.54 | 41.50–62.10 | 11.89–24.11 |
| Malawi | 68.11–91.29 | 4.15–13.65 | 3.79–15.41 | 73.56–89.24 |
| Mauritius | 82.88–90.32 | 87.28–94.12 | 4.98–11.02 | 0.07–2.53 |
| Mozambique | 59.46–73.54 | 22.55–31.25 | 54.62–63.78 | 10.44–17.36 |
| Namibia | 36.89–52.51 | 12.52–22.08 | 31.66–47.54 | 36.12–50.08 |
| Seychelles | 43.55–51.85 | 19.78–30.42 | 38.15–49.85 | 25.22–36.58 |
| South Africa | 46.60–69.20 | 22.52–34.68 | 26.99–39.01 | 33.22–43.58 |
| Swaziland | 23.58–49.02 | 4.25–16.15 | 54.25–82.15 | 9.17–34.03 |
| Tanzania | 81.85–91.15 | 28.13–44.07 | 40.79–56.21 | 10.78–20.02 |
| Uganda | 73.59–90.01 | 45.22–57.58 | 27.22–39.98 | 10.65–19.35 |
| Zambia | 43.21–66.99 | 41.96–59.64 | 31.56–47.64 | 5.21–13.99 |
| Zanzibar | 52.68–59.12 | 32.82–43.18 | 20.31–28.49 | 32.45–42.55 |

From the review folder run `python3 -B finance_on_paid.py /path/to/passos.pdf /path/to/kenya.pdf --detail --check` with PyMuPDF installed. The script checks hashes, reads the percentages by their positions on the page and prints all margins and comparisons. All 84 sets of system bounds agree to published precision and all 546 pair classifications match. I used no pupil records.
