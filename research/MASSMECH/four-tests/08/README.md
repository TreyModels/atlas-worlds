# The Three Values of a Credential

This directory contains the working paper, aggregate inputs and plotting code. The supplement follows the 29 December 2026 plan in PROTOCOL.md (SHA-256 8c9e3afa976f146d658012535afc6df15d6f05cf15e7073ededc23147227d663). The work reuses an inspected archive. Several examples and the groups of 40 and 26 jobs were already known. Neither comparison is an independent sample of employers.

## Reproduce from the release

Use Python 3.10 or later with NumPy, pandas 2.3 and Matplotlib. Run from this directory. The cached TeX build requires the corresponding Tectonic bundle and TeX Gyre fonts. A new installation may need to run without the cache flag once.

    export OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 OMP_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1 NUMEXPR_NUM_THREADS=1
    python3 analysis.py
    python3 run_new.py
    tectonic --only-cached main.tex

The first script replays the earlier bulletin and sensitivity results and draws Figures 2 and 3. Older composition and ILOSTAT summaries remain available for continuity. Their national occupational comparison has been removed from the text. The second script checks the new aggregate counts, agreement matrix, differences and deduplicated public positions, then draws Figure 1. It does not download advertisements, read any personal records, infer what recruiters did or independently transcribe the public forms.

## Rebuild the Subic counts

The [earlier archive](https://github.com/TreyModels/atlas-worlds/tree/7c92d0a0216df06b1f2afafe6dcbd512f8dc682e/research/MASSMECH/subic-occupations) supplies the original parser, archived totals, source manifests and job groupings. Follow its REPLICATION.md in a separate scratch directory. Retain the archive tables in a clean copy and use another working copy for the feed rebuild. Use only a coded.pkl you have built yourself from the public posts. Never load an untrusted pickle. No feed, individual advertisement, employer key, name, contact, application or examiner record is needed in the release.

    python3 run_new.py --archive /path/to/clean/subic-occupations --coded /private/work/coded.pkl

This option recomputes cycle_audit.csv, followup.csv and wording_audit.csv. The 134 source files used here matched the archived SHA-256 values by filename. Contemporary feeds can change. The code checks cell counts and cycle occurrences against the prior extraction before producing aggregates. Failure is a reason to examine version or coding differences before interpreting the result.

- A job means a normalised employer and title. Later means 2019–25. Recurrence uses the 2015 and later periods. The cycle audit counts a junior, senior or K–12 reference once per advertisement. It separately counts completion as the lowest academic route without a trade alternative. The wider text check in the code looks for missed references in the 223 later descriptions. A review of their education clauses found no curriculum-specific comparison.
- The main uncertainty calculation treats all cycle comparisons as unresolved. One of the five jobs without any subsequent generic minimum had only a certificate requirement. The 39/40 sensitivity treats that post as closed to all profiles lacking the certificate. No calculation establishes actual screening. Six targeted queries used the first six distinct job keys among the 26 in ascending order, with employer, title, high school and a pre-2026 date restriction. These covered four firms. Searches surfaced duplicate bulletin postings, unqualified matches and out-of-period notices. None verified differential treatment at the same role and site. Results are a limited search, not evidence of absence.
- In wording_audit.csv, one copy means a distinct case-folded, whitespace-normalised description within the same job and period. The second version removes common submission instructions. Shared body means at least one identical stripped text across periods within job. The experience flag comes from the archive. Duty and footer are text indicators defined in run_new.py. Neither establishes changed responsibilities or identifies a change in the publisher's template. The original broad and narrow degree comparisons, disclosure restrictions and leave-one-employer ranges are in paired_changes.csv and comparisons.csv.
- The same-employer and other-recurring-job groups overlap. Mentions at another title cannot resolve a focal case. A senior high mention in 2015 is a diagnostic for false detections, subject to the existence of early pilots.

## Masked reading

The original reader was the archive classifier. A separate AI reader received shuffled descriptions and the class definitions without the stored dates, firms, job-title fields or labels. The text can itself suggest a date or occupation. The sample used up to four notices per class and period, preferring new employers then new years in deterministic hash order. There were 36 employers and eight years. No baseline notice qualified for the specified-cycle class.

The order of assignment was educational alternatives (A, including different fields), generic high school completion (G), junior or senior completion (S), college attendance or graduation (C), and unclear, omitted or preferred education (U). Other records lay outside the sample. In masked.csv, rows identify archive period and class, columns the second reading. Both U disagreements went to C. The two remaining disagreements exchanged A and C. The overall 32/36 concordance is neither a prevalence-weighted accuracy estimate nor human validation. The masked reader saw no original labels and made no subsequent adjudication.

To repeat with a fresh reader, supply --coded as above and --mask /private/work/masked.txt to a new file outside the release. Review it privately for identifiers before handing it to a reader. Pass the returned CSV with fields mask,label via --assessment along with --archive and --coded. Work in a separate copy. The published checks describe the original assessment. An independent repeat may disagree. Individual labels and source text are deliberately omitted.

## Public position check

These counts come from reading complete lists chosen from a previously explored archive. The legal dates and exclusions come from [CSC Circular 7, pp. 1–2](https://csc.gov.ph/phocadownload/userupload/irmo/mc/2025/MC%20No.%2007%20s.%202025.pdf). The Commission's prospective date was 13 June 2025. The dates below are evidence about published terms. The first day an agency implemented the rule is unknown.

The [February 2015 announcement](https://www.prc.gov.ph/article/prc-announcement-vacant-positions-february-23-2015/2618) had 19 positions and the [July 2015 announcement](https://www.prc.gov.ph/article/prc-announcement-vacant-positions-july-24-2015/2561) had 44. Compare the item numbers in both with each of these central office lists. The source references in Table 4 allow an independent check of each retained comparison. Page numbers include the cover. The September file is a scan checked visually. If the direct links move use the [agency index](https://www.prc.gov.ph/vacant-position-2025).

| Central office list | Grade 10 or trade | Grade 12 or legacy college | Technical Grade 12 or Grade 10 with certificate | Other posts |
|---|---|---|---|---|
| [4 September 2025](https://www.prc.gov.ph/sites/default/files/CENTRAL%20OFFICE%20%28SEPTEMBER%204%2C%202025%29.pdf), 45 positions | 16–17 | 4–5, 8, 14–15, 28, 34–38, 40 | 10–11, 19, 23, 27, 32, 41 | 24 |
| [28 October 2026](https://prc.gov.ph/sites/default/files/CENTRAL%20OFFICE%20%28October%2028%2C%202026%29.pdf), 31 positions | 13–15 | 26–27, 29 | 2, 10, 18, 22–25, 30 | 17 |

The middle columns give printed row numbers. The other posts name degrees. October row 9 also permits a leadership and management certificate in place of a master’s degree. These are the source for public_routes.csv. Count an item once across later lists. The accountant recurred in both, as did one excluded item with a changed title. The result was 12 unique overlaps, three title exclusions and nine retained matches. In public_matches.csv, stable_rating counts the two college-to-Grade-12 matches retaining the Rating Division. Four clerks changed offices. Holding the office fixed leaves a clerk and a professional regulations assistant. Two degree positions provide a wording check only.

The earlier archive had examined March and October 2026. The September 2025 list adds a nearer dated comparison and more matches. An auxiliary inspection of other cached 2026 lists found repeated accountant advertisements without another unique match. These are outside the two displayed lists. No comprehensive series at the June cutoff was recovered. Four public discovery queries covered earlier and later vacancies, the agency index and screening statistics. No aggregate attempted applications, rejections, shortlists or offers by credential and position were found. No contacts were made.

Table 4 can also be read in inputs/public_positions.csv. This file contains nine public establishment items, with no applicant information. The earlier ordinal counts each position in the web announcement from one in publication order. The later PDF links include page anchors. Education columns paraphrase the education standard only. Division names are shortened. The script reconstructs the retained rows of public_matches.csv from these items and checks appearances across dates, unique counts and the two stable Rating Division positions. Title exclusions are manually recorded in the paper. One clerk moved from Registration to Professional Registry as named on these forms. A renamed office and a reassignment cannot be distinguished here.

Among 223 later Subic notices, 186 specified a generic minimum (139 in the consistently generic group and 47 in the mixed group). The rest were 17 trade, one level without clear completion and 19 unclear or omitted. A preference marker may refer to a different desirable qualification in an advertisement that also gives a minimum. A preference by itself never establishes eligibility.
