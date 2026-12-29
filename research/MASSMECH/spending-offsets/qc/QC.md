# Independent check of the payment comparisons

A rise in household payments need not cover a cut in government spending. Between 2016 and 2019 in Austria, direct government payments to secondary institutions fell by 39.70 constant 2015 PPP dollars per resident. The household figure rose by less than seven cents. In Estonia in 2013–16, the corresponding government payment fell by 7.04 dollars and the household figure rose by 11.70. The increase covered the cut in Estonia. These amounts measure what institutions received from each payer. A household payment can include money the government gave the family.

## Who paid more?

I compared primary, secondary and tertiary on the same 73 three-year intervals in 16 reporting systems. Each interval had figures for government, households and all payers combined at all three levels. A cut at one level does not imply a cut at the others.

| Level | Public payment per resident fell | Household payments rose in those intervals | Household rise covered the cut | Reported all-source total rose | Reported total rose every year |
|---|---:|---:|---:|---:|---:|
| Primary | 15 | 9 | 1 | 3 | 0 |
| Secondary | 30 | 15 | 1 | 5 | 0 |
| Tertiary | 30 | 19 | 9 | 15 | 1 |

Estonia in 2013–16 accounts for both school-level cases of full replacement. Four systems account for all nine tertiary cases. Three observations each come from the United Kingdom and the United States, two from Austria and one from France. Several intervals overlap. A stricter check of the accounts in every intervening year leaves 37 intervals in nine systems. Full replacement occurred for 0 of 5 primary cuts, 0 of 16 secondary cuts and 6 of 15 tertiary cuts. With public declines at all three levels in the same interval this stricter sample reduces to four intervals in the United States.

## Three ways of counting

* The earlier comparison uses changes in Eurostat domestic household purchases and UIS expenditure. Differences in coverage, prices and transfers preclude adding them. Eurostat includes pre-primary purchases with primary. A rise in this household series after a public cut does not measure how much money schools received.
* The [UIS guide, indicator 4.5.4, pp. 103–104](https://www.uis.unesco.org/sites/default/files/medias/fichiers/2025/08/EMIS-Operational-Guide-EN-WEB.pdf#page=101) credits transfers to the initial funder. Household plus government funding per enrolled student is a subtotal. Enrolment affects its denominator.
* The [OECD source and destination accounts, version 1.0](https://sdmx.oecd.org/public/rest/v1/dataflow/OECD.EDU.IMEP/DSD_EAG_UOE_FIN@DF_UOE_FIN_SOURCE/1.0?references=all) distinguish direct payments from initial funding. I used the reported total for all sources. The sum of government, the private sector and international payments did not always reproduce that total. I cannot safely assign the unexplained balance to other payers.

In a supplementary check, I compared the positive reported totals with all three components available under normal observation status. The discrepancy exceeded 1% of the total in 252 of 716 annual country-level cells in constant PPP dollars. It also exceeded 1% in 252 cells in constant national currency and 249 in current national currency. A common conversion factor cannot eliminate a discrepancy in the same year. Among 794 positive private-sector aggregates with both components present, five differed by over 1% from household plus other private payments in each unit. The OECD files carry fractional millions despite their display precision. The million-unit thresholds in the main analysis provide a conservative check.

The earlier endpoint screen also missed an apparent category change in Slovenia. The secondary figures roughly halved between 2009 and 2012. The primary series had been included elsewhere until 2009. In 2010 it appeared separately at about the size of the apparent secondary loss. In both 2010 and 2011 secondary carried the flag for inclusion of other categories. I would avoid treating this observation as a cut. Requiring ordinary reporting in each year at all levels excludes it.

## Independent replay

From this release directory use a Python environment with SciPy installed. Only national aggregate records enter these checks.

    python3 -B qc/replay.py ../persistence-hysteresis
    python3 -B qc/detail.py
    python3 -B qc/balance.py
    python3 -B qc/units.py

The optional earlier directory argument checks prior source hashes, resident denominators, 1,858 paired annual rows and 54 event dates. The first program checks the 1,468 three-year windows, all four windows around each event, break-even calculations, the 14 original pairs, 13 aligned country-date comparisons and nine timing tests with Holm adjustment. The second checks 14,130 OECD source records and replays the three sets of event and panel calculations. The third reconstructs the balanced and stricter comparisons from the annual records and counts each country’s contributions. The fourth reproduces the [currency check](currency_check.md) from the additional OECD extract. The repeated-window comparison follows Huntington-Klein, [The Effect, §16.3.1](https://theeffectbook.net/ch-FixedEffects.html), on dependence within countries. Relative timing cannot establish that a public cut caused a family to pay more.
