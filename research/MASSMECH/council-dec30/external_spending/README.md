# When education aid rose, what did it pay for?

Between 2016 and 2019, donors reported an increase of $2.48 million in education aid for Armenia. Scholarships and training in donor countries rose by $2.45 million. Donors’ estimates of what their universities spent on Armenian students rose by a further $2.71 million. The rest of the reported education aid fell by $2.68 million. These are constant 2024 US dollars.

The reverse occurred in Belize from 2018 to 2021. Donors reported $110,024 less in education aid. Once we set aside those two categories, the remaining amount rose by $139,961.

Both examples bear on a question about who paid for school expansion. If I use the total that donors report for a country, I include some of the costs of educating its students abroad. A student can benefit from a place at a university abroad even when the ministry at home receives no money for that place.

## How often did the direction change?

I compared each recipient with itself three years later, using the same dates and the same OECD figures in both calculations. The first includes all the aid that official donors classified under education. The second removes scholarships and training in donor countries (E01) and the indirect costs donors assign to foreign students (E02). The latter are estimates in the accounts. They need not represent cash transfers.

| Change in the reported total | Other aid rose | Other aid held steady | Other aid fell | Complete periods |
|---|---:|---:|---:|---:|
| Rose | 808 | 0 | 101 | 909 |
| Fell | 48 | 1 | 712 | 761 |

The direction changed in **one in nine reported increases**. These 101 periods occurred in 54 of the 134 systems that reported an increase. In the other direction, 48 of 761 decreases became increases, spanning 36 of 135 systems. Across both directions, 72 of 137 systems had at least one reversal. Several three-year periods overlap. Giving each system equal weight within each direction yields reversal rates of 10.3% and 6.4%. Using only periods that share no years gives 31 of 263 and 19 of 251.

Most reversals involved a relatively small change on at least one side. I required both changes to reach $100,000 and 5% of the initial total. Of 829 increases large enough to qualify, 27 coincided with a fall of that size in the remaining funds. The converse held in 11 of 646 decreases. Armenia and Belize are the first examples in each direction when sorted by country code and starting year.

Excluding just the indirect student costs reversed 57 of the 909 increases. Excluding just scholarships and training reversed 46. A period can appear in both counts. The [results](results.csv) include the reverse cases, one-year comparisons and separate checks before 2020 and from 2020 onward.

## What could change these counts?

Of 957 increases with totals at both dates, 48 lacked a component needed for the second calculation. If none of those 48 reversed, the fraction would be 10.6%. If all did, it would be 15.6%. With 61 incomplete reports among 822 decreases, the corresponding limits are 5.8% and 13.3%. These limits exclude periods without both totals. No missing amount was assigned a zero.

The exported values extend to the dollar. The source also specifies three decimal places in millions of dollars. An independent check found this difference after the first count. Allowing $500 either way on each of the six entries leaves all 101 reversals of increases and 47 of the 48 reversals of decreases clear of the wider margin. In the remaining comparison the balance rose by just $1,251.

These are changes in the published totals. The donors that reported, or the purpose under which they recorded an activity, may have changed. Some costs abroad remain in other categories. A donor may also have paid a contractor directly. To find out what the ministry received and spent, we need its [own expenditure records](../first-round/accounts/README.md). Neither series identifies the alternatives a government considered when it accepted an offer.

## Data and replication

Source [OECD (2026), Creditor Reporting System, OECD Data Explorer, CRS flows version 1.8](https://data-explorer.oecd.org/?df%5Bid%5D=DSD_CRS%40DF_CRS&df%5Bag%5D=OECD.DCD.FSD&df%5Bvs%5D=1.8), accessed 29 December 2026 UTC. This extract selects recipient aggregates and converts constant 2024 USD millions to dollars. The OECD bears no responsibility for this analysis. Retain the OECD attribution and pass this requirement on with any reuse under the [OECD data terms](https://www.oecd.org/en/about/terms-conditions.html). See [definitions and timing](DEFINITIONS.md) for OECD reporting instructions. The [inventory](INVENTORY.md) includes early observations. The main comparison begins in 2010, when the classification took effect, and ends in 2025. It covers the entire education sector. It cannot assign aid to primary, secondary or tertiary expansion.

Run in this directory using Python 3.10 or later. The included [national extract](national.csv) contains the 6,502 entries used to construct the pairs. No external libraries are needed to reproduce the numbers.

```sh
python3 -B ledger.py
python3 -B precision.py
```

The [rule](PLAN.md) was recorded before the calculations on Atlas Bridge as 8473e9be-db17-4456-b123-3d742efe3055. The [additional precision check](PRECISION.md) was recorded after the main result and before the additional calculation as a689f1d4-20f6-4eb5-bd6f-bb3451868f79.

- [Pairs](pairs.csv) covers all one- and three-year comparisons in systems appearing in the extract. Suffixes 0 and 1 mark the start and end. T denotes the total and B the balance. Columns beginning with d record changes. The [audit](audit.csv) gives the first reason for exclusion. [Directions](directions.csv) gives the full cross-tabulation.
- [Wider margins](precision_matrix.csv) and [affected or flat cases](precision_cases.csv) show what depends on the declared precision. All other tables keep the original rule.
- To check the source files, rebuild the [first-round extract](../first-round/aid_sources/README.md) with the archived [request and hash list](../first-round/aid_sources/sources.csv). A fresh download may differ. The scripts check the version. Set the argument below to the directory containing the original crs.csv, sources.csv and sources subdirectory.

```sh
python3 -B preflight.py ../first-round/aid_sources/crs.csv > preflight.txt
python3 -B extract.py ../first-round/aid_sources/crs.csv
python3 -B replicate.py ../first-round/aid_sources
```

The independent script reads the original all-donor and modality files, checks each of the 6,502 selected entries against the extract, then repeats the counts from those original files. The released extract allows replication if the online source changes.
