# What did applicants have to finish to work in Subic Bay?

Petron Freeport advertised for a cashier on [14 September 2015](https://mysubicjobs.blogspot.com/2015/09/jobs-in-subic-bay-september-14-2015.html). A high school graduate could apply without work experience. On [18 May 2023](https://mysubicjobs.blogspot.com/2023/05/job-opening-may-18-2023.html) the same employer asked for a senior high school graduate. Had the firm added two years to the minimum education it expected of a cashier? Its [24 July 2015 advertisement](https://mysubicjobs.blogspot.com/2015/07/job-openingjuly-24-2015.html) had already specified college level for a cashier. High school sufficed for the store crew. Which 2015 advertisement one takes as the starting point changes the answer.

## The comparisons

I matched each employer and job title once per comparison. An employer qualified for the main analysis of a particular job if it had explicitly accepted a high school graduate in 2015. I kept alternative routes through vocational training, and I distinguished an employer’s preference for college from a requirement to have attended. The minimum varied across 2015 advertisements for five jobs, including the Petron cashier. A sixth allowed experience in lieu of school. The files retain all six.

| Later advertisements compared with 2015 | Employer and title matches | Mentioned high school in 2015 | Eligible | Later high school, grade unspecified | Vocational or college | Conflicting later minima | No later general school minimum stated |
|---|---:|---:|---:|---:|---:|---:|---:|
| 2025, original comparison | 69 | 19 | 14 | 10 | 1 | 0 | 3 |
| 2022–24, additional search | 176 | 30 | 25 | 19 | 1 | 2 | 3 |
| 2022–25, counting each match once | 187 | 32 | 26 | 20 | 1 | 2 | 3 |

The 26 jobs came from 13 employers. None of the 26 specified either junior or senior high in the later advertisements. In 20 cases the employer used the general term high school in at least one advertisement, with no conflicting minimum in another. A reader cannot tell whether these employers would still accept a pupil who had completed Grade 10. One of the 20, a cook at 01 Property Ventures, needed experience and training to qualify by the high school route. Removing that case leaves 19 of 25.

Subic Drydock’s advertisements for [crane operators in 2015](https://mysubicjobs.blogspot.com/2015/11/jobs-in-subic-bay-november-16-2015.html) allowed high school graduation or vocational training. [In 2025](https://mysubicjobs.blogspot.com/2025/09/job-opening-september-10-2025.html) the firm specified two years of vocational study or college level. Its advertisements for mechanical fitters and QA/QC inspectors varied across the later years.

The same search found employers that added a route into a job. Sanyo Denki Philippines asked for a degree for a QA inspector [in 2015](https://mysubicjobs.blogspot.com/2015/06/job-openingjune-05-2015.html). It accepted vocational study in electronics or a senior high STEM graduate [in 2025](https://mysubicjobs.blogspot.com/2025/08/job-opening-august-26-2025.html). Royal Duty Free Shops specified college level for sales associates [in 2015](https://mysubicjobs.blogspot.com/2015/07/job-openingjuly-08-2015.html) and included vocational and senior high levels [in 2022](https://mysubicjobs.blogspot.com/2022/04/job-opening-april-08-2022.html). Both fell outside the 2015 high school group.

A separate comparison within the later years shows how much the wording could vary. Unified Squad General Services advertised for a bagger [in October 2024](https://mysubicjobs.blogspot.com/2024/10/job-opening-october-30-2024.html) and [again in November](https://mysubicjobs.blogspot.com/2024/11/november-13-2024.html). It asked for senior high graduation or college level. [In March 2025](https://mysubicjobs.blogspot.com/2025/03/job-opening-march-26-2025.html) a junior high completer could apply. Neither year required experience. The advertisements leave the identity of the client open. A [January 2024 listing](https://mysubicjobs.blogspot.com/2024/01/job-opening-january-12-2024.html) also accepted junior high under a shorter company name, Unified Squad General Inc., which the exact match keeps separate.

## Coverage and review

The [Subic vacancy archive](https://mysubicjobs.blogspot.com/) yielded 1,112 public posts over the five calendar years. The feed returned no January 2015 posts. [One post in February](https://mysubicjobs.blogspot.com/2015/02/february-13-jobfair-in-harbor-point.html) announced a job fair and yielded no titles. Dates follow publication in Philippine time. Some posts carry an earlier date in the heading or URL. The archive may omit other advertisements, including ones that used images or a different layout.

The parser reads marked employers and job titles, gives separately marked titles their shared description, and keeps combined titles together. It normalizes capitalization, punctuation, corporate suffixes and parenthesized headcounts. Repeated titles at one employer in one post count once. A later advertisement counts again for the wording frequencies only. The 187 matched combinations come from 70 employers. Related titles at one firm, such as QA Inspector and Quality Assurance Inspector, can refer to the same work.

Of 11,493 later advertisements with text, 212 mentioned senior high and five mentioned junior high, together 1.89%. The 2025 count was 90 of 2,538 (3.55%). These counts include alternatives. A separate flag records K–12 language, which can refer to the curriculum an applicant would teach. One 2015 accounting staff listing from CRESC had a title but no text and could supply no evidence of its educational requirement.

The pay search flagged amounts, currencies and expressions referring to wages or allowances. None of the 187 matched combinations had a pay flag in both periods. A meal subsidy and an allowance could be identified in some later advertisements. No change in comparable base pay could be calculated. The archive records neither who got hired nor what the employer paid. Posting a vacancy in Subic also gives no measure of how widespread a hiring practice was in the Philippines.

## Replication

Use Python 3.10 or later with lxml in a working copy. The source files can contain recruiter contacts. Keep both caches private, outside the repository. Run the commands from this folder. Fetching rewrites the local manifests, so compare them with the published copies for source changes.

```sh
python3 fetch.py primary "$HOME/.cache/subic-primary"
python3 fetch.py extension "$HOME/.cache/subic-extension"
python3 match.py "$HOME/.cache/subic-primary" "$HOME/.cache/subic-extension"
```

The two source manifests record feed URLs, post counts and SHA-256 digests. Blogger can update feed metadata. Compare the publication dates, URLs and title counts in `posts.csv` if the digests change. `coverage.csv` counts extracted titles and nonempty descriptions. `grade_mentions.csv` lists dated descriptions that mention either cycle or K–12. `matched_occurrences.csv` gives the date, source URL and search flags for each matched title. The three files ending in `_pairs.csv` and `comparison_totals.csv` record the comparisons. Pay flags in these files are leads for manual review.

The 2015 exceptions and later vocational classifications in `match.py` record a reading of the original advertisements. A second reader checked the high school cases. The script reproduces those decisions for this archive. Recheck the text at the source before applying the rules to changed posts or other years. The extension followed inspection of the original comparison and shares its 2015 advertisements.
