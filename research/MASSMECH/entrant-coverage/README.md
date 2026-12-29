# Can the entrant registers test the surplus motor?

The [withdrawal experiment](../sustained-expansion/simulation/METHODS.md) gives a place to a member of an entering cohort. The [national forecast](../sustained-expansion/countries/README.md) counts everybody enrolled, including people who entered several years earlier. If students take an additional year to finish, the second figure can rise without any change in the first. The forecast also uses national funding and pay measures in a separate regression. The simulated rules have yet to predict the sequence of actual decisions.

## Can we check the spending reversals?

Of the 15 tertiary systems with an initial gain and sufficient enrolment records in the [five-year comparison](../sustained-expansion/history/README.md), only Latvia and Norway had recorded numbers entering bachelor’s programmes at both the end of the spending increase and five years later. The counts include people who have already attended a different tertiary programme. They do not establish first entry to higher education. Among the nine upper-secondary cases, four had numbers entering at both dates. Three crossed the change in ISCED classification. Only Hungary had both counts under the same classification. The [date audit](reversal_coverage.csv) reports availability alone.

## Start with the register instead

I then looked for systems where, without requiring a spending reversal, I could observe new entrants in a starting year, three years before it and three or five years later. I required the same register segment at all three dates, with measures of household education funding, government education spending and relative employee earnings in the starting year. The [calendar check](calendar_sensitivity.csv) also requires income per resident and the school-age population at the start and three years earlier.

| Entrant measure | Years ahead | Systems before checking training dates | Country-years | Systems clearing the training rule | Eligible country-years |
|---|---:|---:|---:|---:|---:|
| Upper secondary | 3 | 22 | 63 | 0 | 0 |
| Upper secondary | 5 | 12 | 21 | 0 | 0 |
| Bachelor’s or equivalent | 3 | 34 | 162 | 27 | 36 |
| Bachelor’s or equivalent | 5 | 32 | 101 | 0 | 0 |

The [earlier protocol](../sustained-expansion/countries/PROTOCOL.md) excluded the test country's entire fold and required at least 40 earlier windows from at least 12 other systems, with the outcome known by the forecast origin. I carried over those thresholds and the five folds. They were research choices. The 36 windows that cleared this calendar screen began in 2020 or 2021. The accounts come from a revised archive. If I require training outcomes to end at least a year before the forecast origin, nine windows in nine systems remain. That check still assumes current predictors were available immediately. It gives no assurance about actual publication dates.

A different forecast could use more systems. For instance, a model of places alone could dispense with pay. That would change the question. Among the two archived register series checked here neither had 25-year pairs. The earlier [primary series](../../overnight-research-2026-12-23/mass-schooling-figures/direction-111/README.md) measures entry to the last primary grade. It cannot supply the corresponding test of first entry to primary. This check does not exhaust other sources. It did not calculate any new association, forecast errors or direction of entry change.

## A design to consider before collecting more data

First ask how often the available annual records allow an analyst to distinguish a grant that leaves usable buildings from one that leads families, governments and employers to change subsequent decisions. Give each explanation the same initial rise. Include a third explanation in which common economic and demographic changes move all three actors. Simulate the reporting delays, gaps and changes of definition. Require a comparison where the simulated mechanisms really differ in what the observer could record. Measure how often the test detects feedback when present and how often it falsely finds feedback when only persistent places or common development generated the expansion.

Janssen, *Introduction to Agent-Based Modeling*, ch. 13, discusses comparing simulations with multiple empirical patterns. Saltelli et al., *Sensitivity Analysis in Practice*, §§6.1–6.2, describe comparing assumptions that meet specified criteria with those that fail. A separate test of policy effects would require a verifiable start to the intervention and a defensible comparison at that date, as in Hernán and Robins, *Causal Inference: What If*, §22.4. A reversal in an annual spending series need not date the end of a programme. This is a design proposal. No new confirmatory test has been frozen.

## Reproduction

Run `python3 -B check.py /path/to/atlas-repository` with pandas 2.3.3 and the [archived repository](https://github.com/TreyModels/atlas-worlds/tree/e736c8e87275ea9cd5afe242a54c03a58ad38695). The script checks [four source hashes](SOURCE.sha256). It uses only published aggregate series, no imputed entrants or household records. The [upper-secondary archive](../../overnight-research-2026-12-23/mass-schooling-figures/entry-validation/README.md) preserves definition flags. I separate classifications and recorded breaks. The [bachelor’s series](../../overnight-research-2026-12-23/mass-schooling-figures/upper-tertiary-direction/README.md) follows the archive’s provider and break rules, which used the full time span to select providers. That retrospective choice would need review before live forecasting. Same-segment status cannot guarantee comparable measurement.

[Coverage](coverage.csv) counts endpoints and additional starting requirements in sequence. [Windows](windows.csv) lists the country-years with paired endpoints. [Calendar](calendar.csv) gives the training count by fold before checking the demographic and income fields. Overlapping observations from one country share information. Counts are availability checks, not independent experiments or a power analysis.
