# Massification and Its Mechanisms

**Dr. Trey Menefee · Four revised working papers · 29 December 2026**

[Read all four papers](MASSMECH%20-%20Four%20revised%20papers.pdf). The contents page links to each paper. The running headers take the reader back to the contents page. The original series numbers identify the studies across revisions.

| Paper and replication notes | What the additional evidence changed |
|---|---|
| **03** [Forecasting Lower-Secondary Enrolment](03/main.pdf) · [Methods and scores](03/README.md) | Using primary intake reduced mean squared error in next year's log growth by 13.0% in 855 forecasts across 110 systems. In 67 systems the average miss in pupils also fell. A few large misses raised the overall mean absolute error by 2,404 pupils. The interval for that change includes gains and losses. Dated reports in Texas let us check seven forecast years. Adding Grade 6 made six forecasts worse. |
| **08** [The Three Values of a Credential](08/main.pdf) · [Records and coding](08/README.md) | Five clerical posts and a regulatory post in one Philippine agency accepted Grade 12 where applicants once needed two years of college. These were six of nine recurring positions with the same number, title and salary grade. In a separate sample of 40 jobs in Subic Bay, none of 223 later notices said which high school curriculum qualified. The public notices show who met the published education requirement. No data on screening or hiring by credential were available. |
| **01** [The Arithmetic of Educational Inequality](01/main.pdf) · [Survey comparisons](01/README.md) | In seven of eleven systems where fewer than 5% of the poorer group had finished upper secondary, their relative odds improved as the percentage-point gap widened. This happened in one of seventeen starting higher. The common expansion rule beat the historical trend, but its advantage over an unchanged gap was uncertain. Across 30 systems, changes in progression among primary completers accounted for 3.22 points of a 5.21-point narrowing of the lower-secondary gap. |
| **06** [Which Countries Belong Together?](06/main.pdf) · [Experiments and search audit](06/README.md) | In a simulation, countries set aside for evaluation shared shocks with the countries used to choose a grouping. The grouping predicted their estimated returns better than one common average while predicting the assigned returns worse. In a second simulated history the advantage disappeared. Partly pooling the five regional estimates retained an advantage in that experiment. |

## What was fixed, and when

The four studies grew out of earlier work. The original results and three reviews were available when the additional plans were written. Each plan was recorded in Atlas Bridge before its tests ran. [The four receipts](freeze.json) include UTC times, identifiers and SHA-256 digests. [The archival GitHub commit](https://github.com/TreyModels/atlas-worlds/commit/e3bd93d9c66cdca9ade6f07ed68dec402dfa504f) preserves these plans. Each paper identifies the earlier evidence available to its investigator.

- [01 plan](01/PROTOCOL.md). The second survey programme shares a publisher with the first. Only five countries supplied the three valid dates required to assess richer households' subsequent response. The minimum was ten. Suspect values, including Nepal's zeros, remain in the comparison and separate sensitivity checks.
- [03 plan](03/PROTOCOL.md). National and Canadian series are revised observations. The dated Texas reports give a separate check of availability. Future observations were withheld from fitting. No missing score was filled using later years.
- [06 plan](06/PROTOCOL.md). The first comparison concerns the cost of learning a grouping in simulations. The 95,712,009 fits count two earlier searches. The present study audits 272 archived decisions without repeating the two searches. After seeing the reversal in Figure 2, I specified the [second-history check](06/VALIDATION_PROTOCOL.md) and [recorded it separately](validation_freeze.json) before generating fresh shocks. Its results apply to the stipulated model.
- [08 plan](08/PROTOCOL.md). The archive had been examined before. A second AI reading agreed with the classifier on 32 of 36 masked descriptions. The check cannot establish how an employer treated an applicant. The [nine recurring public posts](08/inputs/public_positions.csv) include source links and row numbers for verification.

## Reproduce the papers

Use Python 3.10 with the versions in [requirements.txt](requirements.txt). Install Tectonic to typeset the manuscripts. Run the following from the directory containing this file. Choose a new output folder outside the source directory.

~~~sh
python3 -m venv ../massmech-env
. ../massmech-env/bin/activate
python3 -m pip install -r requirements.txt
python3 reproduce.py ../massmech-replay --pdf
python3 check_claims.py ../massmech-replay
~~~

Omit --pdf to reproduce just the analyses and figures. Use --cached with --pdf when Tectonic already has the packages. A first installation can require network access for those packages. The optional --ids 03 06 flag restricts the run to those two papers. The complete run also checks the main claims and assembles the volume. To verify the files as delivered on macOS, run `shasum -a 256 -c SHA256SUMS`.

The runner copies scripts, plans and inputs into the new folder. It regenerates the result tables there before comparing them with the archive. It accepts numerical agreement within the tolerances in reproduce.py if the text differs. The release run matched all **47 generated CSV files byte for byte**, rebuilt 14 plots including earlier comparisons, and compiled four manuscripts. [The run record](checks/results.json) distinguishes regenerated tables from inputs. [The claim checks](checks/claims.json) use the resulting counts and errors. Timestamps and font versions can change PDF hashes.

In 08 the standard run checks the aggregate tables and draws three figures. Its input tables therefore do not enter the count of 47. For this release a separate rebuild from the bulletin archive and the original masked assessment reproduced the four audit tables byte for byte. The WIDE extraction also reproduced the MICS input from the published April file. [Source checks](checks/sources.json) list the matching hashes. The optional upstream steps, including the Texas downloader, are in the paper directories. Source websites can change. The older DHS results, national extracts, public-position transcription and masked classifications enter as documented inputs. The package excludes private material, individual household data and applicant records.

AI assistants helped prepare and revise text, code, figures and source checks. The release checks include a separate calculation of the grade forecasts, reconstruction of survey cells and odds comparisons, a second implementation of the grouping search and verification of the public position counts. These calculations share source material with the analyses. The texts and tables above distinguish the extra checks from independent evidence.
