# Coverage and replication of the household survey estimates

The local collection contains 23 survey folders with data across Cambodia, Indonesia, the Philippines and Vietnam. A further folder labelled Cambodia 1998 is empty. Of the 23 surveys, 17 standard DHS rounds support at least one comparison. Vietnam’s 2005 AIDS Indicator Survey is reported separately. The archive also contains normalized extracts from these same four countries. A wider cache of published DHS indicators contains fertility and women’s education summaries. It lacks the joint information on age, asset quintile, educational attainment and survey design needed to estimate these gaps.

| Country | Standard household member surveys retained | Coverage limits |
|---|---|---|
| Cambodia | 2005, 2010, 2014, 2021–22 | No linked asset quintile for 2000. At ages 25–34 the first reportable secondary contrast is 2010 and the first higher contrast is 2014. |
| Indonesia | 2002–03, 2007, 2012, 2017 | Only a household file for 1987. No usable overnight-stay variable in the 1991, 1994 or 1997 rosters. A historical wealth file was available for 1997 alone among those three. |
| Philippines | 1993, 1998, 2003, 2008, 2013, 2017, 2022 | The 1998 roster lacks usable evidence for the separate completed-secondary category. Its primary and higher outcomes remain in the file. |
| Vietnam | 1997, 2002 | Both waves distinguish completed secondary from higher education. The samples fail the precision rule for higher education at both ages. The 2005 AIS cannot extend the standard DHS window. |

The year field uses the first year in the local survey label. Indonesia’s 2002–03 survey is ID2003DHS in the DHS catalog and ran from October 2002 to April 2003. Cambodia’s 2021–22 survey is KH2021DHS. These dates indicate when adults reported their schooling. Many had left school long before the interview.

The local recode dictionaries give the same three threshold labels in HV109 for the retained surveys. Vietnam’s additional SHEDU field groups completed upper secondary and higher together, so it cannot separate a university entrant from a secondary graduate. The analysis uses the more detailed HV109. The Philippine transition from an older high school credential to senior high school illustrates why a common label need not imply identical grades. Education above secondary includes courses short of a university degree. Someone in a top asset quintile at interview may have grown up in a poor household.

## Replication

With local access rights, keep the supplied survey files in country / period / release folders. Use lower-case country names and the periods recorded in inventory.csv. From this directory run `python3 surveys.py /path/to/dhs --out /path/to/aggregate-results`. The extraction used Python 3.10.2, pyreadstat 1.3.8, NumPy 1.24.3, pandas 2.3.3 and SciPy 1.15.3. The SHA-256 manifest identifies the PR and WI files by release filename. Redistribution of the source surveys is outside this package.

- **surveys.csv** contains 143 of 170 possible age-by-measure comparisons across the 17 standard surveys. **ais.csv** gives eight of ten from the separate AIS. **omissions.csv** records the other 29. **inventory.csv** describes whole-wave exclusions, wealth linkage, missingness and design choices. **survey_inputs.csv** identifies input versions.
- All outcomes and standard errors are in percentage points. The all column includes the middle quintile and uses the relevant eligible denominator. The columns lo and hi bound the top-minus-bottom gap only. The two age bands overlap. Estimates are for adults in each survey, with no linkage across surveys.
- The Philippine 2003 analysis uses the sample domain and the 2008 analysis uses region. For Indonesia 2007 and Vietnam 1997 and 2002, region crossed with residence replaces strata with a single primary sampling unit. These choices affect standard errors. Weights determine the point estimates. Other retained rounds use HV022.
- Historical wealth files matched all roster members in the retained Philippine and Vietnamese rounds that needed them. Within each eligible age band less than 0.5% of weighted cases lacked either valid attainment or valid wealth. This calculation excludes wholly unavailable questions. It cannot rule out misclassification or differences in coverage between survey rounds.

## Geographic coverage check added after the main extraction

Indonesia's 2002–03 roster represents 26 geographic categories. Later rounds represent 33 in 2007, 33 in 2012 and 34 in 2017. These counts refer to the number of distinct HV024 categories with positive HV005 weight in the full roster. Several areas listed in the earliest dictionary have no positive-weight members in that wave. Administrative boundaries can also change. A comparison starting in 2007 reduces the discrepancy without ensuring that the geographic composition stays fixed. Vietnam's two standard surveys use seven identically labelled regions in each round. The original estimates retain the geographic coverage and weights of each survey.
