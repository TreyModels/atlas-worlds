# MASSMECH · Eight comparisons of educational expansion

Dr. Trey Menefee · 29 December 2026

[Studies, results and limitations](Studies.md) · [Checks on principal estimates](checks/results.json)

This research branch contains Python code, national or group aggregates, derived results and simulations. Manuscript drafts circulate separately on Atlas Bridge. No household responses, applications or personal records are included.

Run in this folder from an Atlas checkout with Python 3.10 and the dependencies in requirements.txt. Choose a new path for the output. Use the optional --checks-only flag to check selected results without refitting.

    python3 -m pip install -r requirements.txt
    python3 run.py /tmp/massmech-rerun

The runner retrieves 36 existing aggregate inputs from the checkout or its local Git history (commit 7c92d0a0) and checks each SHA-256 against inputs.json. It works in a new directory and writes per-study logs, figures and results there. The runner does not retrieve data over the network. The public replication starts with archived aggregates. The optional refresh of study 04 (prepare.py) needs separate local source releases and is not run. The new staff extract in 05 covers national observations for 1995–2024 from cross-level-dec26. Study 07 transcribes the World Bank’s [DRC implementation completion report](https://documents1.worldbank.org/curated/en/909171626090953942/pdf/Congo-Democratic-Republic-of-Human-Development-Systems-Strengthening-Project.pdf), printed pages 36, 42 and 54. Study 08 uses counts from subic-occupations. All data providers retain their applicable terms.

These are exploratory comparisons on previously studied national and aggregate data. Study 03 distinguishes an intake ratio from a reconstructed count. Study 05 returns to a previously selected contrast. Study 06 simulates known outcomes on a historical panel and replays one link, without rerunning the earlier searches. Study 07 proposes a district study of civil registration. Its tabulated programme outputs do not establish the effect on school entry.
