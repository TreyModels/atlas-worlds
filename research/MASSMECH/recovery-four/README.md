# Can national schooling series recover a known state or household intervention?

**The four-way test failed.** In three held-out synthetic settings, the classifier correctly called 43 of 120 standard histories (35.8%) using national reporting calendars. Its frozen success rule required at least 84 correct and at least 18 correct in every group of 30. Always predicting a single class would give 30 correct. Complete annual records gave the same total with different mistakes.

| Actual change | Called neither | Called state | Called household | Called both | Correct with annual data |
|---|---:|---:|---:|---:|---:|
| Neither school intervention | 17 | 8 | 1 | 4 | 19/30 |
| State budget increase alone | 14 | 6 | 3 | 7 | 9/30 |
| Household valuation increase alone | 8 | 5 | 6 | 11 | 3/30 |
| Both | 9 | 2 | 5 | 14 | 12/30 |
| Outside cause: employer vacancies alone | 8 | 0 | 1 | 3 | 6/12 |

The first four numeric columns give all sparse-data calls. Eight of twelve vacancy-only cases were correctly called neither, meeting the separate sparse specificity threshold. That narrow success does not rescue four-way recovery. In each of the four matched arms, the only externally imposed changes were the specified ones; families can respond to state changes and employers can respond in any arm. The target is the imposed intervention, not a claim that an actor was absent or that households became precisely 50% more likely to attend.

## What the test actually saw

The classifier received five changes in national aggregates: completion at three levels and school rolls at two. It was trained on labelled histories from two model settings and tested on all the histories from a third. The classifier never received the size or timing of an input budget, any family preference, identity of the setting, or output by individual pupil. Its correct-call totals on sparse records were 11/40 in exam_race, 15/40 in excess_demand and 17/40 in low_pay.

Real reporting calendars determine availability. All schooling values themselves are synthetic. In the 132 standard and outsider histories, usable sparse indicators were primary completion in 12 histories, lower-secondary completion in nine, upper-secondary completion in 14, and each enrolment series in 128. The sparse experiment is therefore mainly a test of what school rolls can reveal. Both data treatments use changes between two decade means; the annual comparison improves measurement of those means without testing whether a richer analysis of the annual trajectory could recover the cause. The counts apply to this specified classifier, these interventions and these synthetic settings. Different indicator sets (actual funding, fees, school openings, household applications), timing information, or classifiers have not been ruled out.

## Reproduction and scope

[Protocol published before simulation](https://github.com/TreyModels/atlas-worlds/commit/4fa316f5). From the repository root, extract the committed engine with `git archive c4bde804 engine | tar -x -C DEST` into an existing temporary directory. Run `python3 research/MASSMECH/recovery-four/recovery.py DEST/engine` using NumPy, pandas and SciPy plus the archived study inputs. Run verify.py to check hit accounting. The 120 main histories share seeds within matched blocks; reporting the same histories under two measurement rules does not double the sample. None of the 132 runs generated runtime warnings. The [individual calls](calls.csv) include misses, dates-available counts, adjustment arm, scenario, random seed and calendar code. [All confusion counts](confusions.csv).

An independent SOL reviewer recalculated all 264 calls from saved features and checked the calendar masks against the inputs. Across the 42 calendar assignments, only three supplied usable primary completion dates in both decades, three supplied lower-secondary completion, and five supplied upper-secondary completion. Each enrolment measure was usable on 41 calendars. This independent check verified scoring and calendar assignment without rerunning the simulation.
