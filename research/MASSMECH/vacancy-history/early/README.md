# Additional search in the Subic archive

After comparing 2015 with 2025 and then with 2022–24, I added 2019–21. The seven later years yielded 318 distinct employer and title matches with 2015, at 112 employers. They include the matches in the [main comparison](../subic/README.md). This search flagged words wherever they appeared. The search found 53 titles whose earlier descriptions mentioned school. Some mentions concerned alternatives or other jobs. This count cannot serve as the denominator for a rate of change.

Five matched titles mentioned junior high, senior high or K–12 in a later advertisement. I checked the requirements for all five in the archived texts.

| Employer and title | Earlier and later advertisements |
|---|---|
| Petron Freeport, cashier | The requirement changed from college level in [July 2015](https://mysubicjobs.blogspot.com/2015/07/job-openingjuly-24-2015.html) to high school in [September 2015](https://mysubicjobs.blogspot.com/2015/09/jobs-in-subic-bay-september-14-2015.html). The [May 2023 advertisement](https://mysubicjobs.blogspot.com/2023/05/job-opening-may-18-2023.html) specified senior high. The two earlier minima conflict. |
| Rockoil Central Trading, service crew | The employer asked for college level in [April 2015](https://mysubicjobs.blogspot.com/2015/04/job-openingapril-30-2015.html) and accepted high school in [November 2015](https://mysubicjobs.blogspot.com/2015/11/jobs-in-subic-bay-november-17-2015.html). In [July 2021](https://mysubicjobs.blogspot.com/2021/07/job-opening-july-02-2021.html) senior high appeared alongside high school and college level as an alternative. |
| Royal Duty Free Shops, sales associate | The requirement was college level in [July 2015](https://mysubicjobs.blogspot.com/2015/07/job-openingjuly-08-2015.html). Junior high level appeared among the options in [June 2019](https://mysubicjobs.blogspot.com/2019/06/jobs-in-subic-bay-june-25-2019.html) and senior high level in [April 2022](https://mysubicjobs.blogspot.com/2022/04/job-opening-april-08-2022.html). These advertisements refer to a level, leaving graduation uncertain. |
| Sanyo Denki Philippines, QA inspector | A degree in [June 2015](https://mysubicjobs.blogspot.com/2015/06/job-openingjune-05-2015.html) gave way to vocational study or a senior high STEM qualification in [August 2025](https://mysubicjobs.blogspot.com/2025/08/job-opening-august-11-2025.html). |
| Sanyo Denki Philippines, quality assurance inspector | [July 2015](https://mysubicjobs.blogspot.com/2015/07/job-openingjuly-13-2015.html) included vocational or degree qualifications. [June 2022](https://mysubicjobs.blogspot.com/2022/06/job-opening-june-20-2022.html) added K–12 as a route. The two Sanyo titles may describe the same work. |

Two pairs triggered the pay search in both periods. Olongapo Foods required its purchasing officer to pay attention to detail in [2015](https://mysubicjobs.blogspot.com/2015/12/jobs-in-subic-bay-december-23-2015.html) and [2019](https://mysubicjobs.blogspot.com/2019/10/jobs-opening-october-08-2019.html). Subic Ray specified a height of 162 cm for its front desk officer in [2015](https://mysubicjobs.blogspot.com/2015/12/jobs-in-subic-bay-december-28-2015.html) and [2019](https://mysubicjobs.blogspot.com/2019/01/jobs-in-subic-bay-january-14-2019.html). Neither comparison supplied a wage.

The source manifest is in `early_sources.csv`. The files `scope.csv`, `all_pairs.csv` and `occurrences.csv` give counts, flags and dated sources. From the parent folder, use the two caches described in the Subic notes and a separate private folder for the added years.

```sh
python3 early/fetch.py early "$HOME/.cache/subic-early"
python3 early/check.py "$HOME/.cache/subic-primary" "$HOME/.cache/subic-extension" "$HOME/.cache/subic-early"
```
