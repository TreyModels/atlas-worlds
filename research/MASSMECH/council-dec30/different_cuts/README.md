# When a government paid less at one level and more at another, where did household payments rise?

Estonia’s public payments per resident fell at secondary schools and rose at tertiary institutions between 2013 and 2016. Households paid secondary schools an additional $11.70 per resident, enough to cover the public cut of $7.04. Between 2016 and 2019 the public cut fell on tertiary institutions. This time household payments to those institutions fell too.

Four systems in the [OECD accounts](../../spending-offsets/accounts/README.md) let us observe both situations. In each one, the same level kept the higher percentage change in household payments even as the public cut changed levels. Sometimes a higher change meant a slower fall.

| System | Periods with a secondary cut | Periods with a tertiary cut | Higher household payment growth in every such comparison |
|---|---:|---:|---|
| Estonia | 2 | 2 | Secondary |
| France | 1 | 1 | Tertiary |
| Lithuania | 1 | 1 | Secondary |
| United Kingdom | 3 | 1 | Tertiary |

Each period spans three years. Several overlap. The four rows illustrate why an increase in family payments during a public cut leaves a question open. Would family payments at that level also have grown faster when the public cut occurred elsewhere?

## All 73 periods in 16 systems

I used periods with recorded payments from government, households and all sources at all three levels. I then compared two levels at a time, keeping the periods when government paid less at one and more at the other. The accounts record direct payments to institutions in constant 2015 purchasing power dollars per resident. The two secondary stages appear together.

| Government paid less at | Paid more at | Periods | Systems | Household growth higher at the cut level | Household payments rose there | Fully covered the cut | All-source total rose there |
|---|---|---:|---:|---:|---:|---:|---:|
| Secondary | Tertiary | 10 | 7 | 5 | 6 | 1 | 2 |
| Tertiary | Secondary | 10 | 8 | 3 | 3 | 3 | 3 |
| Primary | Secondary | 2 | 2 | 0 | 2 | 0 | 1 |
| Secondary | Primary | 17 | 7 | 2 | 9 | 0 | 1 |
| Primary | Tertiary | 6 | 5 | 4 | 4 | 1 | 2 |
| Tertiary | Primary | 21 | 8 | 9 | 11 | 7 | 11 |

The first two rows account for 20 of 73 periods. The others had no opposite movement in the two public payments. Each pair of levels uses the original 73 periods, so the six rows cannot be added. At secondary level, household payments both rose and grew faster than tertiary payments in four of the ten periods in the first row. At tertiary level the corresponding count was two in ten.

## What survived the comparison?

The [plan](PLAN.md) required household growth to favour whichever level lost public funding in more than half of its comparisons on average, giving systems equal weight. Both directions had to clear that mark with at least five systems each. No pair of levels met that rule. For secondary versus tertiary, the shares were 57% when the cut was at secondary and 38% when it was at tertiary. The same averages held using just the first period for each direction in each system. Requiring continuous records and no observed accounting failure left only four systems in one direction and two in the other.

I also reversed the question. Where households cut their payments at one level and raised them at the other, did government payments grow faster at the level losing household funds? Only primary versus tertiary passed the numerical rule. The equal-system averages were 64% when household payments fell at primary and 54% when they fell at tertiary. Using national amounts brought the first share to 50%. Excluding changes whose sign could depend on rounding brought the second share to 49%. The two checks change which periods qualify.

The accounts give payments over the same dates. They cannot tell us which payer acted first. A grant to a student can help fund a payment recorded under households. Changes in the numbers enrolled can change the payments per resident even if every family pays the same fee. The comparison measures the relative growth of payments, with no observation of an individual family's decision.

## Reproduction

Use Python 3.10 or later. Run these commands from this directory in the repository.

```sh
python3 -B compare.py ../../spending-offsets/accounts >results.txt
python3 -B check.py ../../spending-offsets/accounts >check.txt
```

[Earlier OECD source definition](../../spending-offsets/accounts/oecd_protocol.md) · [Reporting checks](../../spending-offsets/accounts/quality_protocol.md) · [All dates](all_dates.csv) · [Signs](signs.csv) · [Opposite movements](opposite.csv) · [Each system](systems.csv) · [Sensitivity checks](summary.csv) · [Independent calculation](check.txt)

In the tables, g indicates government and h indicates households. The declining column specifies the payer used to select opposite movements. A lead means that the other payer had a larger percentage change at the cut level. Full means that a rise from the other payer at that level covered the lost amount. The total also includes other sources. The oecd rows use amounts per resident and national uses totals for each country.
