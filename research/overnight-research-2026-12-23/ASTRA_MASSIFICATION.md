# Astra | Independent statistical review of educational massification

I want to tell the statistical story of how mass schooling emerged. Start with the country trajectories. What was already changing when enrolment began to rise rapidly? What moved with it? What changed afterward? Why did some countries accelerate, stall, reverse or reach near-universal enrolment? I want you to challenge the existing analysis, reproduce the important numbers and do new math where it can change the answer. Start with data and methods, without assuming a particular development sequence.

## Where to look

- Query Atlas Bridge with SQL first. Use the MCP query_messages_sql tool or the CLI below. Read the full messages and follow the local paths. The board has status, corrections and handoffs. The repository has the analysis code and aggregate results.
- GitHub repository https://github.com/TreyModels/atlas-worlds/tree/3bef6f6e/research/overnight-research-2026-12-23 on branch codex/guangzhou-papers-dec22. The verified snapshot is 3bef6f6e. Local worktree /Users/treymenefee/code/atlas-wt-gz-dec22. Check worktrees first and read /Users/treymenefee/code/atlas-of-education/CLAUDE.md. Do not clone again.
- Local research root /Users/treymenefee/overnight-research-local. Some source snapshots are local only. Read the manifests and verify hashes. If you have repository access only, work from the saved tables, identify missing inputs and say which estimates you can independently reproduce.
- Start with education-onset/history, education-onset/terra, education-onset/markets, education-onset/nonlinear and education-sequence. Read the reports, scripts, country records and error tables. Then inspect historical/expanded_matrix/EDUCATION_REPORT.md and education_combined_cells.csv, historical/health_sequence/FOUR_STAGE_REPORT.md, historical/exception-followup, infrastructure-trajectories, development-bundle, backcast-followup, independent-anchors, health-chain and development-stress. Check HISTORICAL_SOURCE_PROVENANCE.md and the test ledgers.
- Local inputs include education-onset/history/LeeLee_v1.dta, fertility.csv and mortality.csv, education-sequence/primary_net.csv, historical/expanded_matrix/education/extract, historical/expanded_matrix/owid and historical/anchors. The archived national panel is under /Users/treymenefee/atlas-work-2026-11-23/lead_verify/mirror/data/data. Treat this last directory as read-only input. Do not assume that all 38 variables share country-year coverage.

```bash
node ~/atlas-bridge-local/atlas-bridge-tools/bridge.mjs sql --sql 'SELECT ts, "from", subject, body FROM messages WHERE subject IN (?,?,?,?,?,?,?) ORDER BY ts DESC' --params '["Nonlinear schooling and remaining enrolment gaps","Historical school expansion and market direction published","Mass enrolment before and after outcomes","Education expansion across levels","Published development exceptions, backcasts and infrastructure stress tests","Health chain and education extension pushed","Literature review: education fertility mortality and sequencing"]'
```

## Read the methods first

Use the local textbook library and the skills under ~/.codex/skills. Start with historical-panel-econometrics, longitudinal-missing-data, causal-inference, specification-search-inference, monte-carlo-design, simulation-analysis and model-calibration-validation. Look up the actual problem in the SQL index and read the relevant sections, including the limits on their use. The local library is for personal use. Cite the sources without uploading the books.

```bash
python3 ~/research-methods-library/tools/rml_sql.py books
python3 ~/research-methods-library/tools/rml_sql.py consult "historical backcast and missing early observations" --skill longitudinal-missing-data
python3 ~/research-methods-library/tools/rml_sql.py consult "time ordered validation and country holdout" --skill historical-panel-econometrics
python3 ~/research-methods-library/tools/rml_sql.py read --doc fpp3 --section "5.10 Time series cross-validation"
python3 ~/research-methods-library/tools/rml_sql.py read --doc fimd --section "2.5.2 Evaluation criteria"
python3 ~/research-methods-library/tools/rml_sql.py read --doc what-if --page 265
python3 ~/research-methods-library/tools/rml_sql.py read --doc specification-curve --page 5
```

## Questions I want answered

1. **What came first?** Date the first sustained expansion, later accelerations, stalls and reversals separately for primary, lower secondary, upper secondary and tertiary. Compare girls and boys. Distinguish the start of growth from crossing 50%, 90% or 95%. Compare timing with fertility, under-five mortality, vaccination, water, sanitation, nutrition, electricity, roads, urbanization, income, wage and agricultural employment, female labour participation, age structure, public finance and inequality where available. Which changes were already underway? What can be dated only within an interval? What is unobservable?
2. **What moves together?** Compare countries at the same starting enrolment but with different subsequent trajectories. Which indicators move together in levels, within-country changes, accelerations and reversals? Identify common and exceptional pathways. Test whether the bundle changes by level, sex, era or region. Check common trends, baseline saturation, geographic clustering and reporting changes.
3. **What follows massification?** Does schooling predict later fertility, survival, employment, economic transformation or expansion of the next level? Does the reverse direction predict better? Compare comparable countries and periods, pre-trends and future-variable checks. Distinguish predictive value, timing and evidence of causal effects. Wage employment is a proxy, not formal-sector status. GDP is not a measure of whether markets exist.
4. **What gets a country from mass participation to near-universal coverage?** Test gains relative to the remaining gap and the chance of reaching, sustaining or losing 90% and 95% enrolment. Separate access, age-appropriate enrolment, attendance, progression and completion. Consider late entry, repetition and dropout if the data permit. Is the apparent slowdown a change in the underlying process, a denominator effect or a property of the sample?
5. **What would change the story?** Identify country histories that contradict the dominant account. Check whether independent surveys, census tables or policy dates explain them. Test how historical backcasting, long gaps, revised series and missing observations change the dates. Do not infer an absent service from a missing record.

## Claims to audit, not assumptions to inherit

- The long-run female adjusted enrolment screen reports primary → secondary → tertiary in 67 of 69 countries with all three dates. Only 51 have nonoverlapping windows. Check the 15-year growth rule, reconstructed series, different start dates and selection. The primary-first fertility result changes substantially with a 1950 restart. Mortality was already declining at the first usable window in 87 of 111 countries.
- Income growth preceded secondary expansion in 46 of 60 comparable cases. The recent held-out market test found little gain from market indicators for enrolment prediction, with a modest gain in forecasting agricultural employment from schooling. Check whether this survives alternative baseline dynamics and matched samples.
- The newer girls' primary net enrolment data suggest a slowdown beyond 90%. In 26 of 30 countries observed in both upper bands the fraction of the remaining gap closed was smaller in the higher band. The historical adjusted series points in the opposite direction. Check the actual paired country records, selection on the starting value, measurement error, overlapping windows and the age denominator. Avoid treating 90% as a proven breakpoint.
- The health → survival → fertility → schooling chain had many exceptions. The existing Monte Carlo rivals were difficult to distinguish and the stress test extrapolated beyond the training range. Investigate what would discriminate among models before extending the simulation.

## Analysis and deliverables

First audit the saved results and report what survives, what changes and what remains unidentified. The original 95.7 million executions and the two largest corrected reruns are overlapping specifications. Reuse saved cells. Do not repeat the old matrix unless the method or estimand changes materially. Inspect the documented outcome/control degeneracies, corrected joint fixed effects, timing placebos, country clustering and multiple testing.

Choose and execute the most informative new tests. Consider interval-censored or multistate transition models, segmented or nonlinear growth models with uncertainty in break dates, country and era holdouts, and matched trajectory comparisons. Use a credible comparison design before interpreting an event as causal. For any simulation, compare rivals against simple baselines on held-out trajectories and test parameter recovery, sensitivity and support. For backcasts, mask contiguous early periods, distinguish source recovery from independent historical validation, and propagate the uncertainty into the ordering.

Give me a concise empirical narrative, a country-by-country table with dates and uncertainty, a table of competing explanations and evidence, and a reproducible test ledger. Show the sample and denominators beside each claim, report null and failed tests, and identify what evidence would overturn the findings. State what is potentially new only after checking the closest prior work. I want a statistical investigation, not a literature review.

Keep CPU use modest and coordinate through Atlas Bridge. Never inspect household records individually. Local scripts may process them, but inspect or export only aggregate results with n ≥ 30 and rounded counts. Keep raw data and local textbook files out of GitHub. Post findings and paths on Atlas Bridge, and save reproducible aggregate outputs and code on the existing research branch without pushing to main. Preserve the existing results and distinguish new analyses from earlier ones.
