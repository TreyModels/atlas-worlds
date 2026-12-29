# Did education officials cite international rank alone?

In 2011, representatives of 37 education systems described which results from the Programme for International Student Assessment (PISA) had prompted changes in policy or practice. Nineteen systems gave a definite yes for international rank and another eleven attributed a partial role to it.

**All 19 systems that gave rank a definite role also gave at least one other result a role.** Including partial answers on rank raises the number citing rank to 30. Of those, at least 29 and possibly all 30 also cited another result. The six alternatives concerned reading, mathematics, science, change over time, equity and student engagement.

The survey offers evidence that officials took international standing seriously. How much influence it had on a particular decision remains open. A ministry could describe a reading programme as a response both to poor reading scores and to its position in the international comparisons. It could also give those two answers for different reforms in different years. The question covered all previous PISA rounds.

## How we know the answers overlapped

The OECD report publishes question totals and a separate score for each education system. It gives two points for a definite answer, one for a partial answer and zero for a negative answer on each of the seven topics. A system that cited rank definitively and answered no to all six other topics would have scored exactly two. **No system scored two.** A system that gave rank a partial role and denied every other influence would have scored one. Only one system had that score. The tables do not establish which topic accounted for its point.

| Rank answers counted | Systems citing rank | Could have cited rank alone using question totals | Could have cited rank alone using both tables |
|---|---:|---:|---:|
| Definite only | 19 | 0–2 | 0 |
| Definite or partial | 30 | 0–2 | 0–1 |

The question totals alone put useful limits on the overlap. Thirty-five of the 37 systems attributed at least some role to reading. Even if both systems that gave reading no role were among the 30 that cited rank, at least 28 of the 30 still cited both. For equity, the corresponding minimum is 20. [All the pairwise limits](pairwise.csv) use the question totals alone. They concern mentions of a topic, regardless of how many distinct policies were involved.

The published scores and question counts each sum to 302 points. I checked whether all the totals could hold simultaneously. With three possible answers to each of seven questions, there are 2,187 possible patterns. For each pattern the calculation allows a nonnegative integer count. It finds the smallest and largest counts of rank-only patterns consistent with every question total and every score frequency. Both endpoints in the last column can occur. The calculation requires no names or individual answers.

## What the survey can establish

Officials reported the influence of PISA on policy. The survey did not independently verify policy changes or link responses to spending, staffing or enrolment. It cannot separate international competition from efforts to improve learning. A ministry concerned only about its rank might still concentrate on reading to raise it. Conversely, one concerned with reading might use international comparisons to persuade a finance ministry to pay for a programme.

The units are participating education systems. They include separate responses from parts of Belgium and the United Kingdom. This survey cannot establish how often governments elsewhere respond to rank or whether copying peers started mass schooling. The [design review](DESIGN.md) documents coverage and exclusions. The bounds are exact for the reported counts under the stated scoring rule. They offer no protection against errors in the survey or selective participation.

## Source and reproduction

Source Simon Breakspear (2012), [*The Policy Impact of PISA*, OECD Education Working Papers 71](https://doi.org/10.1787/5k9fdfqffr28-en), accessed 29 December 2026 UTC. I used [Question 18 and Table 3.1.1](https://www.oecd.org/content/dam/oecd/en/publications/reports/2012/02/the-policy-impact-of-pisa_g17a20ec/5k9fdfqffr28-en.pdf#page=13) and the [breadth column of Table 3.1.2](https://www.oecd.org/content/dam/oecd/en/publications/reports/2012/02/the-policy-impact-of-pisa_g17a20ec/5k9fdfqffr28-en.pdf#page=15). The analysis uses the seven scored items only. A separate open response does not contribute to the score. Credit OECD and the original author when reusing the derived counts.

The council reviewed the design before logging the [plan](PLAN.md) on Atlas Bridge as eb7c65b9-3516-458a-bde6-7c230b82c308. This is a retrospective calculation. Two readers independently checked the printed counts. The script compares them with the score histogram without assigning an answer to any named system.

```sh
python3 -B bounds.py
python3 -B check.py
python3 -B check.py /path/to/5k9fdfqffr28-en.pdf
```

The first command requires NumPy and SciPy. It uses one solver thread and checks every integer constraint after optimisation. See [results.csv](results.csv) for the limits with and without the score frequencies. The second checks the answers by simple counting. The optional third command checks the PDF hash and extracts the histogram from the score column. The first table is a graphic. The script checks its transcription against an independent reading. The versions tested were Python 3.10, NumPy 1.24.3, SciPy 1.15.3 and PyMuPDF 1.28.2.
