# Would a better result abroad put a domestic target out of reach?

Denmark wanted a place among the five leaders in the OECD’s Programme for International Student Assessment (PISA). Suppose Denmark came fifth. A sixth country could improve enough to overtake it while every Danish pupil earned the same score. Denmark would then miss its goal. In Ireland the government specified how much it wanted to raise the share of pupils reaching a high proficiency level and cut the share at the bottom. In this comparison Ireland could still meet both goals.

Two AI readers independently classified the public descriptions in [Table 3.5 of Simon Breakspear’s 2012 OECD study](https://www.oecd.org/content/dam/oecd/en/publications/reports/2012/02/the-policy-impact-of-pisa_g17a20ec/5k9fdfqffr28-en.pdf#page=27). They considered what would happen if only other countries’ results changed, holding the domestic results and the test scale fixed.

| What would decide success? | Agreed descriptions |
|---|---|
| Domestic performance alone | Finland, France, Ireland, Mexico, Poland and the Netherlands |
| Relative position alone | Denmark |
| Both kinds of objective in the description | Canada, where the examples may concern different provinces |
| Monitoring only | Australia and Belgium’s Flemish Community |
| A proposal | Slovenia |
| Readers agreed the description was insufficient | Belgium’s French Community, Japan and Wales |
| Readers disagreed | Israel, the Slovak Republic and Turkey |

A fixed target can come from an international agreement. Poland used a European proficiency benchmark. Under the stated goal, fewer Polish pupils below that benchmark would count as progress even if pupils elsewhere improved faster. That distinction matters for a theory of international influence. A government can borrow a standard without committing to overtake its neighbours.

Six descriptions clearly allowed success to be judged on domestic performance alone. Denmark provides evidence of the opposite rule. Both uniform accounts fail in this table. Some unresolved descriptions contain recognisable components. Japan sought a leading position as well as changes in pupil performance, but the comparator for attitudes was unclear. Leaving all six unresolved gives separate ranges of 6–12 domestic only, 1–7 relative only and 1–7 mixed across the 17 entries. The three maxima cannot occur together. These are limits on classifications, not sampling intervals.

The two readers agreed on status for 16 rows and on both status and all codes for 14. In Israel they differed on whether relative standing meant rank. In Slovakia they differed on whether a deadline also dated the OECD average. In Turkey they differed on whether the description established a current goal. I retained both readings. Neither reader saw the other’s coding before submitting. They share a model and source and can make the same mistake.

## Coverage and interpretation

The introduction to section 3.5 names Ireland twice. Counting the Belgian communities separately yields 18 distinct jurisdictions in the text. Hungary has no entry in the table. Note 10 excludes Spain. The bounds concern only the 17 printed descriptions. The study summarized responses about objectives and indicators, including some proposals. The descriptions provide no test of motives, compliance, enrolment changes or spending. The [earlier analysis](../policy_rank/README.md) used anonymous totals on influences officials reported. They cannot be linked to named targets here.

## Replication

The [plan](PLAN.md) was logged on Atlas Bridge as 9fbcbeb4-0a88-47bf-8535-4618c8c92051 before the two readings. The council had seen some examples. See [reader 1](reader1.csv), [reader 2](reader2.csv), [comparison](comparison.csv) and [counts](counts.csv). From this directory run `python3 -B compare.py` with the standard library. Supply the PDF path as an optional argument to verify its hash. The script reproduces the counts from the two coded files. Compare the reasons with section 3.5 on printed pp. 25–27 to audit the judgments.

Source Simon Breakspear (2012), [*The Policy Impact of PISA*, OECD Education Working Papers 71](https://doi.org/10.1787/5k9fdfqffr28-en). The table above classifies descriptions in that report.
