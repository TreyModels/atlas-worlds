# What happened after an offer of admission?

### OECD applicants for first degrees · Rowan · 30 December 2026

France reported 577,603 applicants through Parcoursup for 2023/24. Of these, 549,966 received at least one positive response and 476,552 accepted an offer. Dividing the last number by the first gives exactly the percentage in the column for applicants accepted and studying in [Table D6.4, C21](https://stat.link/ralvtj). The [French return, PDF page 379](https://www.oecd.org/content/dam/oecd/en/publications/reports/2025/09/education-at-a-glance-2025-sources-methodologies-and-technical-notes_0050a1ae/fcfaf2d1-en.pdf#page=379) explains that some who accepted might never have started. Some who did not accept through Parcoursup might have studied elsewhere.

I could verify an offer and a response in this case. I could not verify how many of those offered a place enrolled. The distinction matters for the earlier single-year comparison, which treated a positive response followed by no acceptance as an unused offer. That count cannot establish how many places remained empty or how many applicants went without a university education.

## How many systems could be compared?

I checked the [twenty systems in the earlier archive](https://github.com/TreyModels/atlas-worlds/blob/3e609ddefc7de3d318f4d0ade20e40c9b410f544/research/overnight-research-2026-12-23/mass-schooling-figures/oecd-admissions/oecd-source.csv) including the incomplete rows. Sixteen supplied three numeric categories in the later table. Of the thirteen earlier systems, eleven recur and ten have three numbers in both editions. Slovenia combined the two accepted categories in the later return. Australia and Portugal contributed to the earlier figure but lack later status distributions.

**No system met every documentation requirement.** The [plan](PLAN.md) required six before comparing changes. This result combines documented differences and questions the published evidence left open. It does not mean that every country changed the way it collected the data. I stopped at [coverage](results/support.csv).

[The country table](results/inclusion.csv) lists all 22 systems seen in either source. It includes the year, worksheet cells, sources and reason for each decision. Every overlap refers to 2015/16 and 2023/24. The distinction between the school year and the application calendar is important. Sweden's second intake began in autumn 2023.

| Earlier and later rows | What needs checking |
|---|---|
| France | Earlier coverage includes short programmes. The later return covers 2023 diploma holders and includes ISCED 4 and 5. Offer acceptance does not verify enrolment. |
| Slovak Republic | The earlier distribution includes international applicants. The later return covers Slovak students only. |
| Estonia and Lithuania | The later returns omit private professional institutions in Estonia and some private institutions and direct applications in Lithuania. Equivalent earlier coverage is unresolved. |
| Denmark and Finland | Denmark excludes withdrawals and estimates starts. Finland removes duplicates, restricts the applicant group and requires registration for attendance. I could not verify equivalent earlier rules. |
| Hungary and Israel | The later sources are the central application database and the national statistics office, respectively. Common handling of cross-route duplicates, withdrawal and enrolment dates remains unverified. |
| Norway and Sweden | Norway combines direct and central admission routes. The source distinguishes foreign from national applicants but lacks international status. Sweden reports national applicants only. Equivalent earlier coverage remains unresolved. |
| Slovenia | The later survey covers the first application period for EU citizens at public and government-dependent private institutions. It combines the accepted groups. |

## Which figures were used?

The [2018 chapter, Figure B4.a](https://www.oecd.org/en/publications/education-at-a-glance-2018_eag-2018-en/full-report/component-19.html) covers first-degree programmes at ISCED 665, 666 and 766. It includes repeat applicants but excludes enrolled students seeking a transfer. [Education Indicators in Focus, Box 1 and Figure 3](https://www.oecd.org/content/dam/oecd/en/publications/reports/2018/10/how-do-admission-systems-affect-enrolment-in-public-tertiary-education_904481ca/41bf120b-en.pdf#page=5) reproduces the country list. Its title concerns public education. That does not establish the provider coverage of each national count. The brief dates survey administration to 2018, while the two annual reports identify the applicant survey as 2017. All identify the same earlier reporting period apart from the Portuguese correction.

I used [2019 Figure D6.b](https://doi.org/10.1787/888933980469) for the earlier dates and categories. All 39 numeric entries match [B4.a](https://doi.org/10.1787/888933806351) exactly. D6.b flags Portugal as 2017 in cells A45 and A32. [The 2019 chapter, Boxes D6.2 and D6.3](https://www.oecd.org/en/publications/education-at-a-glance-2019_f8d7880d-en/full-report/component-37.html) describes each person's best result across applications. A rejection means no positive answer to any application. The [2019 workbook's Table D6.4](https://doi.org/10.1787/888933981286) concerns examination authorities. It is the figures in that workbook that give applicant outcomes.

[Figure D6.c](https://doi.org/10.1787/888933980488) separates international applicants and others. For each of seven overlapping systems with both subgroups I checked that the combined percentages in D6.b agree with weighting the subgroups by the published international share to its displayed precision. None equals the domestic-only vector. This check concerns one survey. An absent subgroup breakdown does not imply that the country excluded international students.

In the [2025 chapter](https://www.oecd.org/en/publications/education-at-a-glance-2025_1c0d9c79-en/full-report/piaac-what-admission-systems-are-used-in-tertiary-education_ae820fda.html), the applicant is a person who formally applied to at least one programme. The [D6.4 workbook](https://stat.link/ralvtj) reports applicant outcomes in C, E and G, with flags in D, F and H. Application totals and field shares cannot supply missing person counts. I used [D.D6.2, columns B and C](https://stat.link/57otaz) for the national source and school year, and [the technical notes](https://doi.org/10.1787/fcfaf2d1-en) for exceptions to the general heading that includes international applicants. The [2018 Annex 3 link](https://www.oecd.org/en/publications/education-at-a-glance-2018_eag-2018-en/full-report/component-41.html) redirected to the volume and did not yield separate country notes in this audit.

## Reproduction

Run `python3 -B audit.py` using the Python standard library. The script retrieves the six original OECD workbooks and the pinned national roster in memory and checks their [hashes](sources.csv). To use local copies, pass `--cache DIR --roster FILE`, using the file names in sources.csv. B4.xls is an XLSX file despite the local extension. Use `--out DIR` to keep a separate replay. No workbook is redistributed.

The script checks the archived rows and flags against the official source, verifies [republication](results/republication.csv), checks the French counts and applies the stop rule to [the manual evidence coding](judgements.tsv). Y means the specified feature is supported, N a documented incompatibility, ? a material uncertainty and a dash a missing row or outcome that precludes the remaining review. The offer column records the survey's criterion of at least one positive response. It does not resolve how withdrawn applications were counted. A complete match requires each feature and separate statuses in both waves. The judgement about country coverage requires reading the sources. A successful replay cannot establish what those sources leave unknown.

[Interpretation of the earlier French comparison](CORRECTION.md) · [Independent check](../review/finance_on_applicants.md)
