# Did spending on education persist when the pay advantage fell?

### Dr. Trey Menefee · MASSMECH · Exploratory analysis

In Croatia in 2011, employees with an intermediate education earned 31% more per month, on average, than those with a basic education. By 2014 the advantage had fallen to 20%. It remained below its earlier level for another three years. How much did households spend on secondary education over those six years?

Between 2014 and 2017 real purchases per resident rose 42%. Had I started with 2014, I might have taken this to mean that households kept investing despite a fall in the wage premium. But between 2011 and 2014 purchases had fallen 46%. For every hundred units of purchasing power households spent in 2011, they spent about 54 in 2014 and 76 in 2017.

The starting date changes the result in several countries. **Household purchases rose after the initial three-year fall in relative pay in ten of eleven countries. In five they finished above the amount spent before the fall.** Of the six countries where relative pay remained depressed throughout the following three years, purchases rose in all six. Three finished above their earlier levels.

[Chart as PDF](persistence.pdf) · [Country results, including gaps](countries.md) · [Tax receipts and education budgets](government/README.md) · [Independent audit](qc/QC.md) · [Sources and replication](REPLICATION.md)

![Eleven countries with household data, comparing the amounts spent at years 3 and 6 with the amount before the fall in relative pay. Germany and Croatia both increased their spending after year 3, but Germany finished above the initial amount and Croatia below it.](persistence.png)

## What fell?

I compared three pairs of groups in the [ILO earnings data](https://ilostat.ilo.org/methods/concepts-and-definitions/classification-education/). The first comparison divides the mean monthly earnings of employees with a basic education by those of employees with less than a basic education. The second compares intermediate with basic, the third advanced with intermediate. The broad bands give us the longest series. Basic education includes primary and lower secondary, intermediate includes upper secondary and post-secondary non-tertiary education, and advanced covers tertiary education. They only approximate the levels in the spending accounts.

I took the first time each country had five successive annual observations from the same source and with the same reporting notes **and** met the following rule. The first two years give the starting premium. In the next year the earnings ratio must fall about 5% from the previous year. In that year and in each of the following two, the ratio must remain at least that far below its two-year starting value. I chose dates before checking whether I could observe spending. Year 0 immediately precedes the fall. At year 3 we know that the premium has stayed down. The main comparison asks what happened to spending between years 3 and 6.

The distinction between a smaller premium and a small one matters. Germany’s intermediate group still earned 60% more than its basic group at year 3. In Ireland it earned 1.4% less. Only four of 26 intermediate comparisons and four of 14 basic comparisons stayed at or below a 10% pay advantage throughout years 1 to 3. No advanced comparison did. At year 3 the better educated group earned no more than the comparison group in Bosnia and Herzegovina at the basic level and in Bhutan and Ireland at the intermediate level. In Ireland real household purchases of secondary education per resident ended 24% below their year 0 amount. Bhutan’s year 6 falls outside the observation period.

These are averages for employees of different ages and work histories. A change in who gets hired, how many hours people work or the mix of industries can change the ratio. A government’s fiscal return and a household’s expected gain from paying for one more year of school are both beyond what these wages measure.

## How often did spending rise?

The first qualifying falls gave 54 comparisons in 42 countries. The table compares years 3 and 6. I counted a country as holding most of its expenditure if the final amount exceeded 95% of its year 3 amount. Keeping most of an earlier budget is a weaker criterion than increasing it.

| Spending measure | Earlier falls | Spending rose | Median change | Kept over 95% |
|---|---:|---:|---:|---:|
| Household purchases per resident, pre-primary and primary | 14 | 3/5 | +0.27% | 3/5 |
| Secondary | 26 | 10/11 | +4.88% | 10/11 |
| Tertiary | 14 | 5/8 | +4.69% | 6/8 |
| Initial household funding per student, primary | 14 | 3/4 | +15.64% | 3/4 |
| Secondary | 26 | 1/3 | −17.93% | 1/3 |
| Tertiary | 14 | 0/2 | −18.82% | 1/2 |
| Government spending per resident, primary | 14 | 6/6 | +10.86% | 6/6 |
| Secondary | 26 | 5/13 | −1.55% | 10/13 |
| Tertiary | 14 | 5/7 | +3.14% | 5/7 |

The [Eurostat accounts](https://ec.europa.eu/eurostat/databrowser/product/view/tec00134) record household purchases of education services in real terms. The [domestic accounting convention](https://ec.europa.eu/eurostat/cache/metadata/en/nama_10_cp18_esms.htm) can include purchases made locally by nonresidents. Dividing by the number of residents puts the amounts on a common population basis. It cannot identify spending by the families whose children attended local schools. The UNESCO Institute for Statistics (UIS) measures initial household funding per student and government expenditure separately. All eleven countries in the Eurostat secondary comparison were European. Only three of the 26 countries had per-student funding estimates at both dates. We cannot combine these denominators or treat one as corroborating the other.

Among the six countries with both government and Eurostat secondary expenditure at the **same dates**, household purchases rose in five and government expenditure per resident fell in all six. These countries were Austria, Estonia, Germany, Iceland, Ireland and Lithuania. Only Germany and Iceland also belong to the six in the upper part of the figure, selected because the wage premium stayed down. We cannot tell from the accounts whether governments passed costs on to families.

## What if pay stayed down for another three years?

The next table restricts the sample to countries where the premium met the original cutoff in every year from 1 to 6 and spending was available in years 3, 4, 5 and 6. I added the comparison with year 0 after seeing the initial counts. Some year 0 amounts were missing. The third column repeats the first comparison on exactly the cases in the last column.

| Measure | Rose from year 3 to year 6 | Same comparison with year 0 also known | Ended above year 0 |
|---|---:|---:|---:|
| Household purchases per resident, pre-primary and primary | 1/2 | 1/2 | 1/2 |
| Secondary | 6/6 | 6/6 | 3/6 |
| Tertiary | 5/7 | 5/7 | 5/7 |
| Household funding per student, primary | 1/1 | 1/1 | 1/1 |
| Secondary | 1/2 | 1/1 | 1/1 |
| Tertiary | 0/1 | No baseline | No baseline |
| Government expenditure per resident, primary | 1/1 | 1/1 | 1/1 |
| Secondary | 2/5 | 1/3 | 1/3 |
| Tertiary | 4/6 | 4/6 | 3/6 |

The [full accounting](pay_path_summary.csv) separates a sustained decline from a recovery towards the starting premium, a partial rebound and missing pay observations. Among the eleven countries in the secondary household comparison, all three with a recorded recovery and one of two with a partial rebound spent more after year 3. In the six where pay stayed down, increases in Iceland and Slovenia amounted to only 0.51% and 0.59%.

## How much depends on the rule?

The eleven secondary household comparisons are particularly sensitive to timing. Six of twelve countries increased their purchases during the initial three-year interval. Ten of eleven increased them over the next three years. In those same eleven, eight increased them between years 3 and 5, and **five** between years 4 and 7. Moving both endpoints forward one year takes the median change from +4.88% to −0.48%. Only four of eleven exceeded their own pace of growth in the three years before the fall.

With a smaller required fall of two log points, purchases rose in twelve of twenty-two countries. Requiring ten log points left five qualifying pay histories and no secondary household expenditure follow-ups. With stable relative pay, purchases rose in eight of fourteen countries. Where pay initially fell and recovered by year 3 they rose in five of ten. The countries and years differ across these comparisons.

The main statistical question concerned retaining more than 95% of the year 3 amount. At secondary the household estimate was 10/11, with a pointwise 95% interval of 59% to nearly 100%. A two-sided sign test against equal chances gave p = .012. Allowing for the nine [planned comparisons](tests.csv) gave p = .1055. For government secondary expenditure the corresponding fraction was 10/13 and the adjusted p-value was .738. The other seven comparisons had fewer than ten measured countries apiece. None met the adjusted 5% criterion.

If none of the fifteen missing household outcomes met the retention threshold, the share across the 26 countries would be 10/26. If all met it, the share would be 25/26. These limits include countries whose spending series ends too early or does not exist. There is little basis here for giving the eleven measured countries the weight of the other fifteen.

## Did an earlier expansion leave spending permanently higher?

Persistence asks how much spending continued. Hysteresis asks whether the route by which a country arrived at its present wage premium affected how much it spent. I tried to put some distance between those questions in three ways.

First I identified countries where real expenditure had risen by at least 5% in the three years before the pay decline. Among seven with the required secondary household figures, all seven spent more in year 6 than in year 3. Four retained at least 95% of the year 0 amount. Government expenditure per resident met that latter test in three of six countries. [The retained share of the earlier increase](retention.csv) can exceed one when expenditure rises further and turn negative when spending falls below the earlier starting point.

Second I required that the pay premium itself had risen and then come back close to where it began. Only Austria, Finland and Moldova made that round trip under the broad monthly rule, all at the intermediate level. Austria was the only one with the earlier rise in real household purchases and all the required dates. Its purchases rose 9.46% over 2010–13 and fell 34.16% over 2013–16. By 2019 they remained 31.63% below 2013. It had given up the entire earlier gain.

Third I looked for another period in the same country when employees received roughly the same relative pay after a different history. Of the 54 first declines, seven had a comparable stable period and three a comparable recovery. Five pairs had Eurostat purchases at both confirmation dates, seven had government figures and one had UIS household funding. In Germany household secondary purchases were 19% lower at the end of the depressed spell than at the end of the comparable recovery. In Iceland they were 9% higher. The [paired histories](matched_histories.csv) often lie several years apart. Other policies, the cost of provision and the age distribution could all have changed in between.

The ten increases in household spending are real features of one comparison. The choice of dates, the number of reversals and the scarcity of comparable histories keep me from inferring that an earlier expansion locked families or governments into a higher rate of spending.

## A separate check on government resources

The [fiscal comparison](government/README.md) asks what governments spent after real tax receipts per resident fell. Multiplying the tax share of GDP by real GDP per resident gives an estimate of receipts. It cannot tell us how much tax revenue schooling generated.

Ninety systems had a sustained decline. Among those with the relevant expenditure figures, spending per resident rose in 14 of 27 at primary, 15 of 26 at secondary and 19 of 27 at tertiary in the next three years. A subsequent check kept the same twelve systems with all three levels observed and receipts still depressed throughout the following three years. By year 6, seven spent more than before the decline at primary, four at secondary and seven at tertiary. None of the twelve planned fiscal tests passed the separate multiplicity adjustment.
