# Reproduce the Subic Bay comparisons

The release includes derived tables, code, links and hashes. It excludes the original text, contact details, recruiter names and private caches. Use a private working directory outside a public repository. The scripts require Python 3.10 or later, lxml, pandas 2.3 and numpy. Run from a working copy of this folder. The parent directory must be private because the scripts write private intermediate files there.

To verify the archived calculations without fetching posts, run

```sh
python3 verify.py
```

To rebuild from the public feeds, run

```sh
python3 fetch.py ../private-feed
python3 read.py ../private-feed
python3 prepare.py
python3 study.py
python3 verify.py
```

The fetcher reads monthly feeds in Philippine time and checks pagination. For existing monthly caches, supply all directories as separate arguments to read.py. It checks 132 months, unique post URLs and feed counts. The archived sources.csv contains file identifiers, request URLs, reported post counts and SHA-256 digests. A fresh request may change because the website and feed metadata can change. Compare the new source and post manifests against this release before interpreting a discrepancy. The parser and manual decisions are specific to this edition. Never publish private.pkl, coded.pkl or the feed directory. Load only pickle files created by your own local run.

## Tables

- coverage.csv gives the yearly flow from posts to eligible descriptions. posts.csv gives post links and extracted title counts.
- annual_main.csv and annual_bulletin.csv show annual denominators and overlapping flags. The corresponding floors files give mutually exclusive counts. Main excludes external place signals. Bulletin retains all usable records.
- distribution.csv gives period, location, group and floor counts. location.csv separates named local sites from unmarked descriptions.
- crosswalk.csv maps normalized title labels to ISCO-08 major groups. The code −1 means unresolved. Long strings and contact-like labels are withheld. occupations.csv and groups.csv show yearly and period counts.
- cells.csv gives counts by period, firm, title, job and floor. Stable identifiers are the first 12 hexadecimal characters of SHA-256 on the normalized firm, title or firm and title joined with a vertical bar. They are joining keys. matched.csv gives the 299 repeated jobs, their denominators, proportions and observed floors.
- case_links.csv links dated sources for changed jobs with interpretable requirements and matched senior high references. cycle_references.csv links all junior high, senior high and K–12 flags in the main sample.
- comparisons.csv gives proportions and changes on a 0–1 scale. Multiply by 100 for percentages and percentage points. The weight baseline uses 2015 counts on common support. Equal gives each common group one vote. The unit cell_exp adds the experience signal to the employer and title. The no_ambiguous_routes sample excludes preference and alternative flags and retains interpretable floors. The known sample filters individual advertisements. The all_known sample in paired_changes.csv requires every advertisement in the job to qualify. The stable_known sample additionally requires one floor per period.
- paired_changes.csv gives directions of change and the range after leaving out each employer in turn. These are descriptive sensitivity checks.

The archived scripts keep separate flags for wording and classification. The column degree is the broad graduation measure. narrow_degree omits inferred degree fields. college combines degree and level. high is generic high school graduation. shs is senior high completion without a recognized lower or trade route. The annual flag literal_grade searches numeric 10 or 12 with grade or its abbreviated form. A missing schooling requirement is not evidence that an employer accepted any level of schooling.
