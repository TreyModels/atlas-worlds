# How much recorded spending came from abroad?

In Bhutan's public accounts for 2011–21 the median foreign-funded share of education spending was 18.48%. In Guinea-Bissau the median for 2010–22 was 21.92%. In most systems with comparable records the share was much smaller.

I used spending recorded in the same year's public accounts for education and the full government budget. The [Education Finance Watch 2024 database](https://world-education-blog.org/wp-content/uploads/2024/10/EFW2024_Data_1021.zip) includes spending by source in the World Bank's BOOST records. These accounts can include foreign borrowing. A donor that paid a contractor directly could leave no entry in the ministry's budget. [BOOST documentation](https://www.worldbank.org/en/programs/boost-portal/about-boost) · [Technical note](https://www.unesco.org/gem-report/sites/default/files/medias/fichiers/2024/10/EFW2024_Technical_Note.pdf)

## Comparisons on the same dates

Of 533 system-years with both shares in range, 524 in 52 systems passed the additional checks in the [plan](PLAN.md). The check removes Burkina Faso in 2017–20 and Mozambique in 2018–22 because components fail to fit inside the totals. I took each system's median over the years it reported, then gave each system equal weight.

| Recorded expenditure | Median foreign share | Middle half of systems | Median at least 10% |
|---|---:|---:|---:|
| Education | 1.19% | 0.40–6.26% | 9 of 52 |
| Entire government | 9.23% | 3.58–14.04% | 24 of 52 |
| Other than education | 9.71% | 3.97–15.75% | 24 of 52 |

Within each year I also subtracted the share for other purposes from the education share. The median paired difference was −4.27 percentage points after summarising each country. The medians in the table come from different rankings.

Twenty systems reached 10% in at least one year. Jamaica reports exactly 100% foreign funding for the entire budget and for education in both available years. I retained these suspect values under the original rule. Among the 48 systems with at least five years, the education median was 0.96% and eight reached a country median of 10%. Removing systems that never showed any positive foreign education funding left 49 with a median of 1.71%. Among all 52 using only years from 2015 onwards, 50 contributed observations and the median was 1.10%.

Country coverage, government boundaries and the treatment of loans vary. These comparisons describe the share of recorded spending. The effect of an additional grant depends on what the government would have budgeted without it. Neither the accounts nor a donor sector code establish which schools received the funds or what a ministry was required to do.

## Replication

The [summary](summary.csv), [country histories](by_country.csv) and [audit](audit.csv) include separate and common samples. Missing amounts remain missing. In by_country.csv, size counts fiscal years. In audit.csv, gov and edu are foreign shares in percent. Rest excludes education from both numerator and denominator. Difference is edu less rest. The primary table uses nested. Ratios use the same local currency unit for the numerator and denominator.

Run `python3 -B accounts.py` here with pandas 2.3.3 and NumPy 1.24.3. To rebuild national.csv from the archived sources, put the EFW zip and [World Bank country list](https://api.worldbank.org/v2/country?format=json&per_page=400) in a directory as efw.zip and countries.json. Give the directory to accounts.py as its first argument. It checks both hashes before extracting the four fields listed in EFW metadata rows 83 and 99–101. The independent check in ../finance uses ../aid_sources/sources for those two files. The source register can change. The national extract is included for replication. The plan was archived before tabulation on Atlas Bridge as 670244b0-6eee-4fd6-bea1-71c7383220ed.
