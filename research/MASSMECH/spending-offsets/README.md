# When governments cut education spending, did households make up the difference?

### Dr. Trey Menefee · MASSMECH

In Austria and Estonia, households paid secondary schools more while governments paid them less. Between 2013 and 2016 the Estonian government paid $7.04 less per resident and households paid $11.70 more. Total payments from all sources rose 2.00%. Between 2016 and 2019 the Austrian government paid $39.70 less per resident. Household payments rose about seven cents, an amount small enough for rounding to change the sign. Total payments fell 4.08%. All amounts here are in constant 2015 purchasing power dollars.

These are the two cases from the original six secondary comparisons in which the OECD records a public cut and reports both payers at both dates. They also supply complete figures at primary and tertiary level. I show the same two periods at all three levels in panel A. The secondary pay premium determined which dates I used.

[![Direct government and household payments in Austria and Estonia, followed by the number of full and partial replacements in 16 systems](offsets.png)](offsets.pdf)

## What happened in the original six?

The [earlier study](https://github.com/TreyModels/atlas-worlds/tree/f339f9988bf087d52856ff8ca9699f78d4925ac9/research/MASSMECH/persistence-hysteresis) located the first sustained fall in the earnings premium at each education level. I compared spending in the year that confirmed three years of lower premiums with spending three years later. The original government series covered a wider range of spending than direct payments to schools. The household series covered domestic purchases of education services. These two series tell us which way each moved. Their price units and coverage differ. I went back to the OECD accounts to put both payments in the same units and keep the institutions receiving the money the same.

| Secondary | Original real government spending per resident | Original real household purchases per resident | What can be established about direct payments to institutions? |
|---|---:|---:|---|
| Austria 2016–19 | −5.00% | +3.84% | The household increase covered about 0.17% of the cut. |
| Germany 2010–13 | −2.68% | +23.77% | Public payments fell $10.34 per resident. Comparable household amounts are missing. |
| Estonia 2013–16 | −1.55% | +124.18% | The household increase covered 166% of the cut. |
| Ireland 2015–18 | −0.67% | −7.36% | Direct public payments rose $92.31 per resident. Even on the original definition, the real national budget rose 3.47% as the population grew. |
| Iceland 2008–11 | −12.74% | +0.51% | The OECD comparison is incomplete. In separate UIS accounts, both initial funding sources fell per student. |
| Lithuania 2009–12 | −23.21% | +52.84% | Public payments fell $147.38 per resident. The entire ending household payment was $7.13. Even starting from zero, households could have covered at most 4.84% of the cut. Total payments fell 22.17%. |

The last calculation is an upper bound. I did not fill in Lithuania’s missing household starting amount. The original five increases in six countries include rebounds. Of the five with both original series also available before earnings premiums fell, only Estonia and Iceland ended with higher household purchases than at that earlier date. Germany and Iceland were the only two of the six with premiums continuously below the cutoff in the following three years.

The original primary comparison has no public cut. Both tertiary cuts, in Hungary and Norway, coincided with increases in household purchases. The OECD lacks complete household comparisons for both. See [all 14 country and level comparisons](cases.md) and the [underlying accounts](linked_cases.csv). The earlier result concerns the direction of household spending. Only Estonia demonstrates full replacement in the original secondary group.

## Did spending keep growing at each level?

I then dropped the earnings requirement. The same 73 three-year intervals in 16 countries have government, household and reported all-source payments at all three levels. They cover 2005–2020 and overlap. A cut means a fall in real direct government payments per resident over three years. A household covers the cut in full when the increase in its payments at least equals the public loss. The OECD records who paid the institution. A household could pay fees with a government grant.

| Per resident | Total rose (out of 73) | Public cuts | Household payments rose | Covered entire cut | Total rose during cut | Total rose without a cut |
|---|---:|---:|---:|---:|---:|---:|
| Primary | 60/73 | 15 | 9/15 | 1/15 | 3/15 | 57/58 |
| Secondary | 48/73 | 30 | 15/30 | 1/30 | 5/30 | 43/43 |
| Tertiary | 55/73 | 30 | 19/30 | 9/30 | 15/30 | 40/43 |

The one primary and one secondary replacement both occurred in Estonia in 2013–16. Four countries account for all nine tertiary replacements, Austria (2), France (1), the UK (3) and the US (3). Several cuts were small. When I required a fall of at least 5%, households covered one of ten primary cuts, none of twelve secondary cuts and two of seventeen tertiary cuts. Both tertiary cases were in the UK. [Amounts and country counts](balanced_size.csv)

Growth here means that the final amount exceeded the starting amount. I also checked each intervening year. During public cuts, reported total spending per resident rose in every year in **none of the 15 primary intervals, none of the 30 secondary intervals and one of the 30 tertiary intervals**. In a separate check of whole national budgets over the same 73 intervals, public payments fell 16, 24 and 21 times. The national total rose during 4, 2 and 9 of those cuts. [Year-by-year checks and national totals](balanced_summary.csv)

In just eight intervals, public payments per resident fell at **all three levels together**. Households covered no primary or secondary cut and two tertiary cuts. The latter occurred in overlapping US intervals. All-source payments grew in one primary, three secondary and four tertiary comparisons. [Simultaneous cuts](accounts/simultaneous.csv)

## How far can we take the comparison?

Household payments seldom covered a substantial public cut in this sample. These accounts cannot tell us which families faced higher bills or whether a government changed its budget in response to what households had already paid. Government payments form a large part of the total, so the difference between periods with and without a public cut is partly arithmetic.

Two cautions matter for the tertiary comparison. First, the OECD reports total payments separately. Its components do not always add to that total. Requiring observations in every year at every level and dropping detectable accounting discrepancies leaves 37 intervals in nine countries. Households then covered 0 of 5 primary, 0 of 16 secondary and 6 of 15 tertiary cuts. Only four countries contributed those 15 tertiary cuts. Second, the [UIS comparison](accounts/README.md) assigns transfers to the original funder and measures funding per student. On its own wider sample the counts were 14/126, 19/130 and 26/172. A much higher rate of replacement at tertiary level does not emerge consistently across the two definitions.

The [timing tests](methods.md) produced one further lead. In 23 countries household purchases of pre-primary and primary education rose more often after primary public spending fell. The difference in frequency was 24 percentage points. The household series combines two levels, the public series covers one, and only three countries supported the same timing comparison in both sources. The difference was zero in those three. This result cannot establish that families made up a loss to primary schools.

### Replication

[Methods, coverage and code](methods.md) · [Detailed accounts and source links](accounts/README.md) · [Independent checks](qc/QC.md) · [Chart PDF](offsets.pdf) · [File checksums](SHA256SUMS)

The package contains aggregate inputs, scripts and results. The original 5/6 comparison was known before this extension. The analysis plans distinguish the new exploratory tests from later checks. No individual household data enter the package.
