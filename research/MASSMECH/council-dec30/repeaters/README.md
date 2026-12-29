# How often did repeaters account for the whole increase in primary enrolment?

The Philippines reported 36,013 more primary pupils in 2006 than in 2003. Over the same three years the number repeating a grade grew by 84,071. This left 48,058 fewer pupils who were not repeating. The official primary school age population grew by 369,675 and the gross enrolment ratio fell from 102.73 to 100.09.

Across 127 school systems, I found 864 three-year periods in which primary enrolment rose. In 27 periods across 19 systems, the increase in repeaters equalled or exceeded the increase in total enrolment. In the other 837 periods the number of pupils who were not repeating also rose. A pupil could have advanced a grade or returned to school. The counts tell us little about new admissions or what pupils learnt.

| Change in repeaters when primary enrolment rose | Three-year periods | Share of periods | Mean share across 127 systems |
|---|---:|---:|---:|
| Fell or stayed the same | 486 | 56.25% | 59.29% |
| Rose by less than total enrolment | 351 | 40.63% | 37.86% |
| Rose by at least as much as total enrolment | 27 | 3.13% | 2.85% |

Some countries reported many more years than others. For the last column I calculated each system’s share of increases in the relevant category, then gave each system equal weight. The descriptive 95% interval for the 2.85% estimate ran from 1.37% to 4.85%. The [system counts](results/systems.csv) include the systems where repeaters never accounted for a whole increase.

In 55 of 710 periods when enrolment fell, the fall in repeaters equalled or exceeded the fall in enrolment. Across the 112 systems with a decline, the mean share was 10.16% (6.25% to 14.58%). In 455 periods repeaters fell by less than total enrolment and in 200 they rose or held steady. No qualifying period had the same total enrolment at both ends.

## What did the gross ratio measure?

The [pupil count and gross enrolment ratio](results/signs.csv) moved in opposite directions in 520 of 1,574 periods. Enrolment rose while the ratio fell in 341 periods. A further 179 saw the opposite. The official age population can grow faster than enrolment, as it did in the Philippines, or shrink faster.

In 343 periods the gross ratio rose at least three percentage points. Across the 100 systems with such rises, it rose by an average of 7.49 points. Changes in the number of repeaters contributed 0.35 points, other pupils 8.23 points and the age population −1.10 points, subject to rounding. The [decomposition](results/ratio_terms.csv) also shows the changes in repeaters and other pupils per hundred people of official school age. Each of those ratios already incorporates the change in the age population.

A comparable earlier ratio was available in 1,313 periods. Of the 351 periods preceded by a rise of at least three points, the ratio rose that much again in 122, changed by less than three points in 132 and fell by at least three points in 97. Of the 329 preceded by a fall of at least three points, 50 saw a rise of at least three points. A rebound need not regain the previous level. The [transition table](results/transitions.csv) includes all nine paths and the 261 periods missing an earlier comparison.

## How much did coverage matter?

The [coverage counts](results/coverage.csv) begin with 217 school systems and 20 possible starting years from 2002 to 2021. Only 2,291 of 4,340 periods had valid enrolment, repetition and population figures at both ends. Omitting flagged observations except explicit zeros left 1,630. Requiring a known, unchanged official entry age and primary duration in all four years left 1,574 periods in 142 systems across seven regions. Of these, 1,342 overlapped an earlier eligible period. The same children can appear several times.

| Check | Periods when repeaters accounted for at least the whole increase / all increases | Systems with increases | Mean share across systems |
|---|---:|---:|---:|
| Origins three years apart | 8 / 298 | 112 | 1.99% |
| Periods ending before 2020 | 19 / 661 | 119 | 2.90% |
| Starting ratio below 90 | 4 / 158 | 31 | 1.15% |
| Include national and UIS estimates | 40 / 1,170 | 164 | 3.90% |
| Neither endpoint above 130 and movement at most 20 points | 21 / 799 | 125 | 2.57% |

Both teacher counts were available without flags in 1,270 periods. Among the 701 with rising enrolment, teacher numbers grew by an average of 7.73 log points across 114 systems. A teacher count cannot show how many places a school offered. The [period records](results/periods.csv) retain the cases without comparable teacher reports. Reporting is uneven, particularly in North America where the three qualifying periods came from one system and none registered an increase.

[Regional shares and intervals](results/shares.csv) · [All exclusions](results/eligibility.csv) · [Sample sizes](results/samples.csv) · [Definitions and replication](METHODS.md) · [Frozen plan](PLAN.md)
