# Who paid for extra lessons in Grade 6?

In Kenya, 87.7% of Grade 6 pupils reported taking extra lessons outside school hours. In Mauritius, 86.6% did. A ministry looking at those two figures would have little reason to distinguish the two systems. Yet among pupils taking extra lessons, 57.9% in Kenya and 90.7% in Mauritius reported that someone paid the teacher. The questionnaire did not ask who paid or how much.

I compared 14 school systems in the second Southern and Eastern Africa Consortium for Monitoring Educational Quality study (SACMEQ II). The study covered Grade 6 pupils in registered mainstream primary schools in 2000, except in Mauritius (2001) and Malawi (2002). The schools excluded from the sample varied by system. Pupils could report studying a language, mathematics or another subject outside school hours. A separate question asked about payment. The [survey coding instructions](../review/payment_scope.md) count a missing or contradictory answer to the payment question as unknown for a pupil classified as taking lessons. The rules classify a pupil who left every subject blank as taking no lessons, even if the pupil reported paying a teacher.

I assumed that the published table used the same rules and weights to identify lesson recipients in both questions. The [source check](SCOPE.md) and [independent review](../review/finance_on_paid.md) explain the evidence for this assumption. I allowed every unknown payment to go either way. With rounding and sampling uncertainty, the resulting range for the share of all Grade 6 pupils receiving paid lessons was **39.9–70.8% in Kenya and 72.3–85.8% in Mauritius**. Allowing another 10% of lesson recipients to be missing from the payment distribution made these ranges overlap. That 10% is a sensitivity check. The survey gives no such estimate of missing answers.

## Would the order of the systems change?

I compared the 14 systems in 91 pairs. A reversal requires a higher share receiving extra lessons in one system and a higher share receiving paid lessons in the other. Both differences must hold across the full ranges. Counting a pair as unresolved means that either comparison, or both, could go either way.

| Allowance for uncertainty | Same order | Reversed | Unresolved |
|---|---:|---:|---:|
| Rounding and all unknown payments | 46 | 2 | 43 |
| Also allow for sampling error across all 56 survey estimates | 19 | 0 | 72 |
| Also allow 10% further omissions from the payment distribution | 13 | 0 | 78 |
| Allow 25% further omissions in place of 10% | 9 | 0 | 82 |

Two pairs changed order before accounting for sampling error. For Kenya and Mauritius, sampling uncertainty left the order of *all* extra lessons unclear even though the payment ranges stayed apart. For Mozambique and Zambia, both comparisons became uncertain. Across the 91 pairs, I could establish agreement in only 19 cases. The absence of a clear reversal leaves 72 comparisons open. To assess whether wealthier families bought an advantage would require information about household resources and who paid for the lessons.

## How to check the comparison

The [plan](PLAN.md) preceded the calculations. I had already seen examples in the published table. The main comparison allows for rounding, unknown payments and sampling error. These 91 pairs reuse the same 14 surveys. They supply no independent sample of 91 experiments.

Let T be the share taking lessons, and Y and N the shares of recipients who reported payment and no payment. All three quantities are proportions. If the reporting base is complete, the smallest possible paid share is T × Y, and the largest is T × (1 − N). For an additional missing fraction q among recipients, the endpoints become T × (1 − q) × Y and T × [1 − (1 − q) × N]. The script imposes the restriction that payment, no payment and unknown add to one. All 14 rows admit a solution after rounding.

For each of the 56 published estimates I allowed half a last digit of rounding on the estimate and on its standard error. I used a normal critical value of 3.3223 for approximate simultaneous 95% coverage with a two-sided Bonferroni correction. This conservatively combines marginal intervals when the table supplies no covariances. The normal approximation may be poor near the endpoints. These ranges cannot account for missing reports of extra lessons, mistakes in pupils’ answers or children outside the survey population.

Download [Ana Filipe José Passos (2009), Table 7.10](https://repository.up.ac.za/bitstreams/cfee5b18-8c41-4491-8738-b7d30cab3f5e/download#page=217) as `mozambique.pdf` and [Onsomu, Nzomo and Obiero (2005), Tables 3.17–3.18](https://nicspaull.com/wp-content/uploads/2011/04/kenya-report-2005.pdf#page=176) as `kenya.pdf` into the same directory. Keep the review folder alongside this folder. With Python 3 and PyMuPDF (tested with 1.28.2), run the following from this folder.

    python3 -B check.py /path/to/pdfs
    python3 -B replay.py /path/to/pdfs

The scripts verify file hashes, extract the published table and check the Kenyan row against the national report. The independent script reads cells by position and checks the corners of the feasible range. The replay compares every classification and interval. No pupil files are required.

[System ranges in percentage points](results/bounds.csv) · [Every pair](results/pairs.csv) · [All six scenarios](results/summary.csv)
