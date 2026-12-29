# How often did enrolment continue to rise when spending fell back?

Consider Argentina. From 2011 to 2015 the government increased real spending on tertiary education from about 336 to 377 constant purchasing power dollars per resident. In 2016 the amount fell to 349. By 2020 it had fallen to 283. The tertiary gross enrolment ratio rose from 77 in 2011 to 84 in 2015 and 99 in 2020. The ratio counts everyone enrolled per 100 people of the official age. Some of the increase can come from the number of people in that age group falling.

I looked for the first four-year rise of at least 10% in public spending per resident that ended with spending in the next year back to within 5% above the starting amount or lower. I then compared the gross enrolment ratio in the fourth year with its value five years later. I kept the first episode even if the enrolment record was incomplete. The [original plan](PROTOCOL.md) covers three definitions of a reversal, three indicators and three follow-up periods.

| After a reversal in public spending | Primary | Upper secondary | Tertiary |
|---|---:|---:|---:|
| Systems with a first episode | 22 | 26 | 31 |
| Enough calendar time for five years of follow-up | 22 | 24 | 28 |
| Enrolment ratios at all three comparison dates | 16 | 11 | 18 |
| Of these, with a gain over the first four years | 10 | 9 | 15 |
| Of those, with a further gain five years later | 4 | 5 | 14 |
| With both gains in the ratio and in the number enrolled | 3 | 3 | 11 |
| Possible count with both ratio gains among all systems with enough time | 4–7 | 5–18 | 14–24 |

Of the 14 tertiary systems with a further gain, 11 also had more students than in year four. In nine of the 14, government spending had risen back above the 105% threshold by the last year. In four it was still below the threshold. One final spending figure was missing. The stricter rule requires spending above baseline throughout the first four years and back below the threshold in years five and six. Only three tertiary systems had the initial enrolment gain and the necessary data under that rule. Two grew further.

At 25 years I could follow only three primary systems, no upper-secondary systems and one tertiary system with all three enrolment ratios. The [full table](counts.csv) also gives results for household funding and relative pay. Using the same main rule at five years I found further increases in two of four primary systems, six of eight upper-secondary systems and seven of seven tertiary systems with an initial enrolment gain after household spending rose and fell. The household account combines all levels. Only one primary and one tertiary pay episode, and none at upper secondary, had the required enrolment history and an initial gain.

## How common was further expansion?

I added [two comparisons](FOLLOWUP.md) after seeing the 14 of 15. In each case I took the same years and asked how often the gross ratio rose again elsewhere after an initial rise. I then compared each case with a system where spending per resident stayed at least 10% above baseline in year five. The match had to start the follow-up within 15 points on the ratio, 10 points on prior growth and a factor of two on income. I chose the closest available match before requiring subsequent enrolment records.

| Level | Further rises after spending fell | Mean share rising again elsewhere in the same years | Further rises in matched cases | Further rises in matched comparisons |
|---|---:|---:|---:|---:|
| Primary | 4/10 | 51.8% | 2/7 | 5/7 |
| Upper secondary | 5/9 | 71.5% | 3/5 | 5/5 |
| Tertiary | 14/15 | 78.8% | 12/13 | 8/13 |

[Twelve of 13 matched tertiary systems](matches.csv) rose further after a spending reversal. Seven gained more points than their matched comparisons. The median paired difference was 2.35 points. Nine distinct comparison systems supplied the 13 matches. A comparison system can also experience its own reversal at another date. Neither the matches nor the same-year percentages adjust for why spending fell. The dates measure changes in an annual account. They cannot tell us whether a government withdrew a temporary programme, made an emergency cut or changed its reporting.

## Who finished?

The [published DHS comparisons](survey_comparison.csv) measure primary completion at ages 15–24, upper-secondary completion at 20–29 and the completion of at least two years of higher education at 25–29. I averaged the two lowest and the two highest household asset quintiles separately. Each level has 33 survey pairs. For 26, 18 and 18 pairs respectively I could measure the national gross enrolment ratio in both survey years.

Among the 15 primary systems with a rising national ratio, completion rose for both wealth groups in 14. It also rose for both groups in 10 of the 11 with a flat or falling ratio. At upper secondary the two figures were 14 of 16 and two of two. In higher education they were 16 of 17 and one of one. The [second comparison](survey_counts.csv) moves the enrolment dates five years earlier. These adults generally made their schooling decisions before the survey. We cannot match them to the students on the rolls. Nor could I construct a broad joint sample of household, employer and government decisions from these records.

## A check on the assumptions in the simulation

The [equations](../simulation/METHODS.md) assume that 10 of every 100 places need replacing each year. I asked how many additional places public investment would supply once a very small expansion had lasted long enough for graduates to enter employment. Suppose the system has as many additional pupils as places, families can pay, and the public budget ceiling does not bind. For one additional place, the equations give 0.8 additional qualified workers in the corresponding stock units. With all responses active, the change in effective demand is 1.4716 times the response multiplier g. The implied annual investment per extra place is 0.18 × 1.4716 × g² − 0.10 × g.

At half, central and one and a half times the reference response, the equations therefore supply the equivalent of 1.6, 16.5 and 44.6 new places per 100 extra places a year. At g ≈ 0.832 the model just replaces the ten it loses. The [calculation](replacement.py) also follows a tiny perturbation for 25 years at each school level. This describes a local balance in the chosen equations. A four-year grant can expire well before the first additional graduates take jobs. No estimate of a country's response strength enters this calculation.

## Data and reproduction

[Source hashes](SOURCES.sha256) refer to [MASSMECH at 044048bb](https://github.com/TreyModels/atlas-worlds/tree/044048bbe62e997cee63d141e74f38cd0b70e4fd/research/MASSMECH). The national extract uses UIS OPRI rolls and SAP denominators for levels 1, 3 and 5T8, UIS government expenditure in constant PPP units divided by population (levels 1, 2T3 and 5T8), UIS household education funding as a share of GDP multiplied by real GDP per person, and the ILOSTAT monthly pay series. Employee earnings compare basic with less than basic, intermediate with basic and advanced with intermediate. The government secondary account covers both secondary levels. The archive retains agency estimates and flags. For the [DHS comparison](survey_changes.csv) I used only derived differences between published WIDE aggregates. No household records enter any file.

Run the [package replay](../replay.py). The script episodes.py reads series.csv.gz and survey_changes.csv. In [episodes.csv](episodes.csv), y0 is the baseline, y4 the end of the initial increase and y5 the following year. The horizon runs from y4. The column still_low refers to the final observation alone. A blank means unavailable. The prefix ger denotes the gross enrolment ratio. The bounds allow missing observations to go either way where the observed endpoints permit it. The scripts followup.py and replacement.py implement the two [later checks](FOLLOWUP.md).
