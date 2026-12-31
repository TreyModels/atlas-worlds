# Education requirements in China's national civil service examinations

The 2019–26 national recruitment plans list 131,550 positions with 250,134 planned openings. From 2020 to 2026, the total rose from 24,128 to 38,119. Openings that listed junior college as an accepted level fell from 717 to 58. Those accepting a bachelor's as an exact level rose from 22,184 to 33,890. The same market offered more openings overall and fewer routes for someone stopping at junior college.

The largest change occurs outside jobs we can match across the two years. For the 900 matched recruiting functions, junior-college access fell from eight openings to zero. The other 651 of the 659 lost openings lie outside the match. This includes cases where the same work may have been advertised under revised wording. The notices alone cannot identify how many jobs were created, abolished or relabeled.

## What each column measures

The examination year labels the recruitment cycle. The 2026 announcement appeared in October 2025. A position is a line in the plan. An opening is one place counted in 招考人数. All reported counts use the latter unless specified. No adjustment is made for later cancellations, actual hires, exams, applicant numbers or vacancies outside the national examination.

The education column 学历 enumerates accepted levels. The separate credential column 学位 can impose an additional restriction. In 2019, eight openings listed 大专或本科 and explicitly demanded 学士, so only 560 of the 568 openings admitting junior college on the education field remained possible. No such conflict appears for junior college from 2020 onward. The corresponding-degree condition 与最高学历相对应的学位 leaves the status of a junior-college diploma uncertain. Use the following columns in slots.csv and provincial.csv.

- `junior_school` includes 大专及以上, 大专或本科 and 仅限大专. The corresponding components are `junior_up`, `junior_or_bachelor` and `junior_only`.
- `junior_possible` excludes any explicit higher degree requirement. It is an upper count based on the two fields alone. `junior_no_degree` counts rows explicitly stating 无要求. `junior_conditional` gives the difference. The more restrictive series also declines, from 154 in 2020 to 36 in 2026. The full 2019–26 series starts at 387.
- `bachelor_possible` counts openings admitting someone with a bachelor's and the corresponding degree. Add 仅限本科, 本科及以上, 本科或硕士研究生, 大专或本科 and 大专及以上. This overlaps with junior access. `graduate_minimum` requires a master's or doctorate. `graduate_only` is the subset explicitly limited to either a master's or a doctorate.
- `degree_override` counts a named credential exceeding the education minimum. `tax_openings` covers department names containing 税务. `tax_minimum` counts their openings requiring at least a bachelor's. `tax_junior_possible` and `tax_bachelor_possible` use the same definitions as above. The main tax series fell from 193 junior-college openings to zero. The remaining agencies fell from 524 to 58. Total openings rose in both groups.
- These measures describe access by schooling and credential alone. Majors, qualifications in the notes, years of experience, political affiliation and local or programme eligibility can narrow it further. In particular, the degree question matters most in 2020, when 563 of 717 junior-college openings carried a corresponding-degree condition.

## What a recurring title means

The 2019 tax notices routinely used 科员, a staff grade. In 2020 the familiar label was 一级行政执法员, a first-grade administrative enforcement officer. A revised civil service law introduced a new rank structure in 2019. The separate enforcement sequence has eleven levels, with this grade second from the bottom. A numbered suffix distinguishes recruitment lines. It does not guarantee the same assignment or applicant pool. See the [civil service law](https://wb.flk.npc.gov.cn/flfg/PDF/a4eda488197f43099e611ccef594f0bd.pdf#page=3), [explanation of the grade reform](https://www.ndrc.gov.cn/fggz/gbzj/xxyd/202201/t20220124_1312814.html) and [enforcement rank rules, articles 10–11](https://www.mee.gov.cn/zcwj/zyygwj/202309/t20230918_1041119.shtml).

The title 一级行政执法员(一) alone covered 2,451 recruiting units, 109 normalized duty descriptions and 4,674 openings in 2020. By 2026 it covered 2,479 units, 42 descriptions and 5,514 openings. The same title can cover different work. Different titles can also cover identical duties. See common-titles.csv for titles with at least 100 position lines in any one year and sector.

Match the department, recruiting unit, reported workplace, full title and normalized duty description of at least ten characters. Retain the suffix and use one-to-one pairs for counting changes in minimum education. There are no strict 2019–26 matches. Dropping the title yields 87 common cells and only 32 one-to-one pairs. Hence the primary long comparison starts in 2020. The 900 common cells account for 1,895 openings in 2020 and 2,035 in 2026. Of the 894 unique pairs, 881 retained their minimum, ten raised it and three lowered it. All 13 changed the language of their major restrictions. None of the 51 pairs retaining both the majors and experience requirements changed the education minimum.

The 341 functions appearing in all seven annual plans are particularly selective. All were tax functions, and none admitted junior college in 2020. Of 329 with exactly one line in each year, none crossed the bachelor's threshold and one changed its graduate requirement temporarily. The stable group therefore gives little information about how junior-college access disappeared. Across a wider set of 12,796 functions with at least two unique annual appearances, the earliest-to-latest comparison yields 178 upward and 18 downward crossings of the bachelor's threshold. These cover different periods and do not establish a single national transition rate.

## Eight changes, two offices

All eight upward crossings in the paired 2020–26 comparison come from one provincial department, Qinghai tax administration (130134). Three were in Yushu City and five in Maqin County. Both offices offered five openings in 2020 and five in 2026. All ten were open to junior-college graduates at the start and none at the end. The eight linked lines went from eight to ten openings. They shared one description, tax and fee collection, administration and services. All moved from 大专及以上 with no degree requirement to 本科及以上 with a corresponding degree.

The changes included other eligibility rules. Seven dropped a Qinghai household registration or local-origin condition. Two Yushu lines switched from Chinese language and journalism to disjoint economics and management fields. The other six retained some overlap in permitted subjects. Two Maqin lines introduced gender conditions. Two lines changed service-programme and experience requirements in opposite directions. The same tasks, title and place establish a change in formal recruitment terms for these offices. They do not identify a rise in the schooling requirement holding the applicant pool fixed.

Only four of the eight endpoint-linked lines recur in 2021. None recur in 2022–23. A missing office-year in qinghai-offices.csv means no line in that annual national notice, not an observed zero in the workforce. The grouped codes in qinghai-upgrades.csv allow checking each line against the workbooks. For an independent example, [Yushu in 2020](https://ha.huatu.com/zt/gkzw/2020zw/content/130134_300110035002.html) reproduces the junior-college condition. The comparison uses the original workbook rows throughout.

Dropping the title and requiring unique office, location and duty matches leaves 164 pairs with no upward bachelor's crossing. The eight lines belong to two groups with multiple identical descriptions. At the cell level, this broader match captures a loss of 32 junior-college openings. Retaining the title alone instead captures 37. Most of the national decline remains outside matched functions in either case.

## Geography and source checks

The province describes 工作地点, the reported workplace, rather than the recruiting office or settlement location. Codes in provincial.csv follow the first two digits of mainland province-level codes. The 2019 notices identify 7,979 openings by provincial prefix and 6,558 by a unique city prefix. The 2020–26 notices all have a provincial prefix. The [city list](https://raw.githubusercontent.com/china-data/administrative-divisions/master/dist/cities.json) is a public mirror whose [documentation](https://github.com/china-data/administrative-divisions) references 2021 statistical divisions. The exact file hash is in place-design.sha256. Earlier names 莱芜市 and 那曲地区 are assigned to Shandong and Tibet. No opening is unassigned. All 248 province-year totals and all sector sums reconcile to the national counts. A missing provincial-sector record denotes zero openings in that sector. In 2020, 23 provinces had at least one junior-eligible opening. In 2026 four did, Xinjiang with 35, Inner Mongolia with 14, Jilin with eight and Chongqing with one.

The [national notices archive](https://github.com/xhowu/guokao-jobs-map/tree/main/data/%E6%8B%9B%E8%80%83%E7%AE%80%E7%AB%A0) mirrors historical recruitment plans, including a 2020 workbook combining the original four sheets. The archive's inventory is reproduced locally in sources.md. notices-sources.csv supplies each source URL, filename, byte length, Git blob identifier and SHA-256. crosschecks.csv records independent annual totals and links to government or contemporaneous reporting. Some government releases round counts. These checks verify coverage and file identity against the mirror. They cannot establish the provenance of every individual cell.

## Reproduction

Download the eight workbooks using notices-sources.csv and save them under the indicated filenames. Save the city list as cities.json. Use Python 3.10 or later with pandas, numpy, openpyxl and xlrd 2.0.2. Run each script in this directory.

```sh
python3 prepare_notices.py
python3 linkage.py
python3 notices.py
python3 places.py
python3 audit.py
python3 published_figures.py
```

The initial and follow-up plans are notices-plan.md and slot-plan.md. The hash manifests record the locked analysis files. coverage.csv and linkage_support.csv document coverage. education.csv tabulates the two education fields. annual.csv gives line- and opening-weighted counts. changes.csv reports one-to-one comparisons. first_last.csv uses the earliest and latest unambiguous annual appearances of each function. decomposition.csv reports changes in opening shares. slot-change.csv decomposes opening counts using the average of endpoint weights and rates. membership.csv gives the matched subsets. provincial-sector.csv and provincial-change.csv give the sector and endpoint breakdowns. audit.py checks hashes, counts and the two local office comparisons. No personal records are needed.

## Published comparison

The evidence table in evidence.csv covers studies of Chinese recruitment requirements. The separate published-figure2.csv transcribes the [published chart](https://ars.els-cdn.com/content/image/1-s2.0-S0001691826000971-gr2.jpg) in [Liu et al.](https://doi.org/10.1016/j.actpsy.2026.106298). The sample concerns entry-level recruitment. The study describes the shares as postings and also presents recruitment volume. Only the displayed percentages are used. After normalizing rounding, the share listing bachelor's or above rose from 13.8% in 2018 to 47.9% in 2024. Among those specifying any schooling, the change was 23.2% to 53.6%. Of the 34.1 percentage point increase, 11.5 reflect more explicit requirements and 22.6 a higher bachelor's share conditional on specification, using midpoint weights. Changing platform coverage and job mix can affect both quantities. The figures do not track the same employers or assignments.
