# ccporg.org: audit, scrape and network analysis

Written by an AI assistant (Claude Sonnet), 8 December 2026, working from the site snapshot "as of 2026-12-07". The person-level data this report describes is NOT included in this repository (see data/README of the findings page).

## 1. Site audit
- **Operator:** "Organization Department Plaza" (組織部廣場), run by DeepContext China (chinacontext.org), an independent think tank funded through Patreon.
- **Access:**
  - robots.txt is `Allow: /`.
  - There is no terms, licence, about, data or API page; all probes returned 404. Nothing forbids scraping, but no reuse licence is stated, so treat redistribution as unlicensed.
  - There were no logins, paywalls, CAPTCHAs or rate limits.
  - No text addressed to an AI was found.
- **Data used:** the site's own front-end JSON feeds: `net.json`, `events.json`, `tiaokuai.json`, `np/index.json`, `politburo-net.json`, `china-provinces.json`, and 256 person shards. These are not an offered bulk download.
- **Entities:** people only, about 12,600 ids. There are no organisation, post or faction nodes.
- **Events:** 3,554, from 2025-01-01 to 2026-12-07.
  - 801 investigation announcements covering 795 people: 332 in 2025, 469 in 2026.
  - **No years before 2025.**
- **Relations:** all derived by the site from CVs.
  - Co-service, graded A or B.
  - Succession, follow-transfer, schoolmate (7 pairs), native place (1 pair) and brief overlap.
  - Rumour links taken from YouTube commentators.
  - There are no family, sponsor or CCDI edges.
- **Person attributes:** dated CV segments, rank at event time, region, and a system label for about 2,000 people. There is no birth year, no structured education and no faction field.
- **Source quality:**
  - The data is compiled and derived; events link to the originating notices.
  - Coverage is department/director-general rank and above, with at least two career segments, and it is uneven.
  - Only events carry publication dates. Everything else is stamped with the 2026-12-07 snapshot.

## 2. Scraping
- **Client:** stdlib urllib with User-Agent `research-crawler (academic network analysis)`, one connection, at least 1.2 s between requests, and a cache keyed by URL hash.
- **Requests:** 274 logged fetches on 2026-12-08, all HTTP 200 (`raw/_requests.log`), plus about 12 curl probes. The raw cache is about 193 MB.

## 3. Files (`data/`)
| File | Content |
|---|---|
| `nodes.csv` | 12,633 persons. Investigation, sanction and judicial dates are separate columns. Faction and birth year are blank. |
| `edges.csv` | 26,578 rows: co_service 18,494; brief_overlap 4,017; succession 3,270; follow_transfer 789; schoolmate 7; native_place 1. Co-service rows carry interval flags (`start_explicit`, `end_explicit_in_cv`, `end_imputed`). |
| `edges_adapter_format.csv` | Columns in the format `empirical_adapter.py` expects. |
| `edges_rumor_excluded.csv` | 140 rumour rows, excluded from every graph. |
| `events_ledger.csv` | 3,554 events, each type in its own row, with publication date and source URL. |
| `person_year.csv` | 165,465 rows, 11,031 persons, 2012–2026. |
| `appointment_to_investigation.csv` | 539 investigated people. |
| `ccporg_cosservice_strict.graphml` | Primary graph: 6,406 nodes, 11,851 edges. Verified co-service with explicit ends only. |
| `ccporg_all_relations_derived.graphml` | All relation types as a labelled multigraph. |
| `analysis_results.json`, `analysis_centrality.csv`, `analysis_log.txt` | Results. |
| `figs/fig1–3` | Network coloured by Louvain community; community composition by province; ego networks. |

Edge eligibility:
- A row counts as `verified` when it is co-service, its start matches a published CV start, and the pair has no rumour link (18,001 rows). The A or B grade alone did not qualify.
- The lenient robustness graph allows imputed ends: 7,885 nodes, 16,797 edges.
- `empirical_adapter.py` rejects every row for any cutoff before 2026-12-07. That is correct: no row has an earlier verifiable publication date.

## 4. Results (primary graph)
1. **Structure.**
   - Density is 5.8e-4. The giant component holds 98% of nodes. Mean degree is 3.7, the maximum 43, and transitivity 0.10.
   - Assortativity is -0.50. This is a construction artefact: the site keeps off-stage neighbours only when they link to an on-stage person.
2. **Centrality.**
   - The top degree and betweenness figures are mostly serving provincial leaders with no recorded fall.
   - Eigenvector centrality is dominated by one dense Guangdong tenure clique. That reflects graph structure, not power.
3. **Communities.** Louvain finds 90, with modularity 0.94. Alignment is measured by normalised mutual information (NMI) against a shuffled-label null:
   - province 0.66 vs 0.11 null;
   - system label 0.27 vs 0.26;
   - sector 0.016 vs 0.011.

   Communities are provincial. There are no faction labels to compare against.
4. **Clustering of the investigated** (2025-26, 250 in the graph). Shuffling labels within degree bins:
   - Investigated-to-investigated edges: 119 observed vs 88 expected (p = 0.007). With province strata added: 119 vs 105 (p = 0.13).
   - Share of investigated neighbours: 0.112 vs 0.054 (p = 0.001). With province strata: 0.112 vs 0.063 (p = 0.001).

   There is a modest excess of investigated neighbours after controlling for province. It is suggestive only.
5. **Fallen neighbour and later fall.**
   - With degree-matched risk sets and 1,000 date permutations: 58 observed vs 53.9 expected. The excess of 4.1 is below the null mean of 9.5 (p = 0.98).
   - The 90-day lag, lenient graph and all-nodes variants give the same answer.
   - **There is no evidence of sequential contagion.** The clustering in item 4 fits batch or province-level campaigns better.
6. **Appointment to investigation** (539 people). Median 69 months, with quartiles 44 and 109. Only 19% fall within 36 months.
7. **Composition.**
   - 10,076 nodes have no event recorded.
   - 1,563 were appointed with no fall recorded.
   - 795 were investigated.
   - 199 had a sanction or judicial referral only.

## 5. Limitations
- **Window and selection.**
  - Investigations are observed only from 2025.
  - Controls are people with a news event, so there is no national denominator.
  - About 80% of nodes are off-stage with no event, which means unknown, not clean.
- **No pre-outcome freeze.** CVs and edges come from one snapshot.
- **Imputed ends.** About 30% of co-service rows have imputed ends. The primary graph excludes them.
- **Co-service is not patronage.** It is undirected and shows no sponsorship or faction.
- **Noisy heuristics.**
  - `sector_rule` and `promoted_after_2012` are keyword rules.
  - Rank is known only at event time, and the 2025 shard events lack it.
  - In the GraphML and centrality files `rank_latest_event` is blank; it is populated in `nodes.csv` and `person_year.csv`.
- **Uncorrected p-values.** The p-values are not corrected across the nulls tried. The site's own p<0.1 labels were not reused.

## 6. `person_year.csv` notes
- **Event and censoring columns.**
  - `event_investigated` is 1 in the announcement year and 0 in 2025-26 otherwise (`event_status = no_event_recorded`, meaning unknown). It is **blank for 2012–2024**, because no events were collected for those years.
  - `censored` records exit after investigation or after the last CV post.
- **Blank or partial fields.**
  - `faction`, `faction_source` and `patron_id` are blank on every row: the only available claims are rumours, which are excluded.
  - Province is filled for 44% of rows.
  - Rank is filled for 2025-26 only.

## 7. What this can and cannot inform
- **Sponsor-protection collapse:** only weakly, because there are no directed sponsor links. No sequential spread was found.
- **Inherited obligations:** not informed.
- **Network contagion of purges:** partly informed. There is clustering but no timing signature, so it cannot be separated from common campaign exposure.
- **Three-way comparison:** no faction, performance or loyalty measures, so it can supply only outcome-pattern targets (timing, provincial clustering, months in post).

## 8. Reproduction
- Python: a Python environment with numpy, pandas, scipy and networkx.
- Run from this directory: `code/fetch.py`, `code/fetch_shards.py`, `code/build_tables.py` (about 2 min), `code/analyze.py` (about 10 min).
