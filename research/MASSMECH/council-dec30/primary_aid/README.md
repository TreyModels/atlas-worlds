# Did primary school staffing follow aid payments?

Donors reported more money for primary education in 107 of 202 comparisons and less in 95. I checked each change against the number of teachers per child of primary school age in the recipient system. In 100 comparisons staffing had already moved in the same direction as the money. In 100 it moved in that direction afterwards. Thirty-seven of the earlier matches disappeared and 37 others took their place.

For example, aid to Albania rose from $1.56 million in 2013 to $2.58 million in 2014, in 2024 dollars. Between 2015 and 2018 the number of primary teachers fell from 10,119 to 9,723. The population of primary school age fell faster, from 178,225 to 163,407. The country had more teachers per child even as it employed fewer teachers. In 24 of the 145 periods when staffing per child rose after the payment comparison, the teacher count either fell or stayed the same.

## What counted as a match?

For the Albanian comparison I checked the direction of change in staffing from 2009 to 2012 and again from 2015 to 2018. A rise counted as a match because the aid figure rose. Where payments fell, a fall in staffing counted as a match. I applied this same rule to 47 systems, counted ties separately as nonmatches and gave each system equal weight. Some contributed more periods than others. This accounts for the small difference between the two percentages in the first row despite the identical raw totals.

| School measure | Earlier matches | Later matches | Difference in percentage points |
|---|---:|---:|---:|
| Teachers per child of primary age | 50.56% | 50.36% | −0.19 |
| Teachers | 53.96% | 52.38% | −1.58 |
| Pupils | 48.71% | 53.30% | +4.59 |
| Primary-age population | 55.71% | 54.72% | −1.00 |
| Pupils per child of primary age | 47.67% | 53.80% | +6.13 |

Differences use unrounded values. The first row tests the timing prediction. The remaining rows show why the measure matters. The share of matches rose for enrolment. The school roll includes pupils outside the official age range. The ratio in the final row cannot tell us how many more children of the official age attended.

The predicted advantage for later staffing did not appear. Eleven systems had a higher match rate afterwards, 14 had a lower rate and 22 had the same rate. The 95% bootstrap interval for the average difference runs from −12.36 to +12.25 percentage points. The comparison leaves substantial room for an advantage in either direction.

## What else could give the same result?

A donor can pay for materials or teacher training. A ministry can plan recruitment before the donor records the payment. A school can add teachers during the two years left out of this comparison. The analysis would miss an immediate response that ended there. A small payment also carries the same weight as a large one within a system.

I compared the earlier and later staffing changes with changes in aid to each other recipient observed in those same years. This gives a check on common timing. The other payments matched later staffing 0.98 points more often than earlier staffing. Subtracting that difference from the recipient’s own difference gives −1.17 points. Shared shocks and differences in the programmes that donors funded remain possible.

Omitting each system in turn gave differences from −2.37 to +1.98 points. Keeping the earliest period in each system and the next one only when it shared no year with the first left 58 periods and a difference of −5.32 points. I resampled all periods of a system together in 9,999 bootstrap draws. The interval describes variation across systems under an independence assumption. It leaves common donor shocks and selection into reporting unmeasured.

## Sources and coverage

The [OECD Creditor Reporting System](https://data-explorer.oecd.org/vis?df%5Bag%5D=OECD.DCD.FSD&df%5Bid%5D=DSD_CRS%40DF_CRS&lc=en) reports disbursements by official donors for primary education under purpose 11220. The [2000](https://one.oecd.org/document/DCD/DAC/STAT%282000%297/en/pdf#page=18), [2007](https://one.oecd.org/document/dcd/dac%282007%2939/final/en/pdf#page=94) and [2014](https://one.oecd.org/document/DCD/DAC/STAT/RD%282014%293/RD2/en/pdf#page=17) descriptions cover a wider range of activities than hiring teachers. Payments can reach providers outside the government budget. [UIS national data](https://download.uis.unesco.org/bdds/202611/OPRI.zip) supply counts, age definitions and reporting sources. Countries may report fiscal and school years on different calendars.

Of 1,667 pairs of consecutive payments in 142 systems with a first year from 2002 through 2014, 565 pairs had ten consecutive years of pupil and teacher reports. Requiring ages left 406, stable entrance age and duration left 371, and continuous reporting sources left 202 in 47 systems. All 202 passed the check for negative corrections. The first payment year in this sample ranges from 2003 to 2014. These records cannot represent recipients that reported only occasionally. The [four-level coverage audit](../stage_aid/README.md) explains why the timing comparison concerns primary education alone.

## Replay

Atlas Bridge recorded the [plan](PLAN.md) as 96a12b14-311b-4ba1-b2ff-27d79a5b295d before the analysis. The [inputs](national.csv) contain the two payment amounts in millions of constant 2024 US dollars and the four school endpoints. The [periods](directions.csv), [cross-tabulations](cross.csv), [system counts](by_system.csv), [summary](summary.csv), [diagnostics](checks.csv), [omissions](omit.csv) and [same-year comparisons](same_year.csv) retain both matches and misses. Directions use −1, 0 and 1 for decline, tie and rise. The difference column subtracts the earlier match indicator from the later one. See [eligibility](eligibility.csv) and [availability](support.txt) for the exclusions.

Run in this directory with Python 3.10 and NumPy 1.24.3. The first script regenerates the comparison tables. The second computes the same contrasts independently from the national inputs, including a check of the interval with exact arithmetic.

```sh
python3 -B score.py
python3 -B check.py national.csv
```

The optional source replay needs the [collector output](../first-round/aid_sources/README.md) and UIS archive of the same vintage, the [system frame](../guarantees/systems.txt) and the collector’s [manifest](../first-round/aid_sources/sources.csv). The extraction repeats the coverage check and rebuilds national.csv. The last command verifies 254 distinct annual amounts against four source files.

```sh
python3 -B extract.py /path/to/aid_sources/crs.csv /path/to/OPRI.zip
python3 -B score.py
python3 -B check_payments.py /path/to/aid_sources
```

The tables credit the OECD and UNESCO Institute for Statistics. The derived tables are available under [CC BY-SA 3.0 IGO](https://creativecommons.org/licenses/by-sa/3.0/igo/). The providers do not endorse the analysis.
