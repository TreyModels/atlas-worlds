# Who required a ninth year of school?

Of the 21 systems reporting eight compulsory years at some point before a comparison year in 2010–13, seven reached at least nine and stayed there in the following report. Four of the seven went beyond nine. Among the 14 eligible systems in 2016–19, only Tuvalu crossed the threshold. Its [Education Order, sections 3–5](https://tuvalu-legislation.tv/cms/images/LEGISLATION/SUBORDINATE/1984/1984-0014/1984-0014_1.pdf) already covered the school years in which children turned seven through fifteen, with exemptions. It commenced in 1984. The UIS change in 2018 cannot establish a new law that year.

| Compulsory minimum | Crossings / eligible system-years 2010–13 | 2016–19 | Earlier system average | Later system average |
|---|---:|---:|---:|---:|
| Eight | 0/30 | 0/36 | 0% | 0% |
| Nine | 7/72 | 1/54 | 13.89% | 2.38% |
| Ten | 10/245 | 3/221 | 8.71% | 3.39% |

The [plan](PLAN.md) gives each system equal weight after averaging its eligible years one year below the threshold. The change at nine less the average change at eight and ten was −8.85 percentage points. The prediction missed. Too few systems crossed to report an interval under the rule set in advance. No sustained reversals appeared from the three exact thresholds in either period. [Counts](results/cells.csv) and [comparisons](results/comparisons.csv) include missing reports, other dates and tuition guarantees.

Mira pointed out that the set of eligible systems changed. Requiring eligibility in both periods gave +0.93 points, but it eliminated all seven earlier crossings at nine. A government retaining an extension ceases to be eligible. This comparison selects on subsequent history. It cannot correct the original estimate.

The [27 reported crossings](results/events.csv) from six to eight years up to at least nine over 2004–21 include Angola in 2016. [Law 17/16, articles 12 and 31](https://lex.ao/docs/assembleia-nacional/2016/lei-n-o-17-16-de-07-de-outubro/) covered the first secondary cycle through grade nine, also the existing end of that cycle. Other dates need care. [Albania's 2006 report](https://planipolis.iiep.unesco.org/sites/default/files/ressources/albania_prsp_annual_progress_report.pdf#page=69) describes nine years for new entrants in 2004. UIS records the change in 2012. These documentary checks leave the frozen counts unchanged.

Only [eight cases](results/matching.csv) had eligible comparisons, all by 2013. In primary, lower secondary, upper secondary and tertiary respectively, just 2, 2, 3 and 4 pairs had subsequent pupil changes and 3, 1, 1 and 1 had staff changes. No pair had later staffing across all levels. [Delivery](results/delivery.csv) reports log changes and [school histories](results/school_changes.csv) give endpoints. Neither administrative convergence nor symbolic adoption can be inferred from these sparse comparisons.

## Replay

Run Python 3.10.2 with NumPy 1.24.3. Run python3 -B score.py then python3 -B verify.py here. Both accept --archive FILE for a local [UIS February 2026 SDG.zip](https://download.uis.unesco.org/bdds/202602/SDG.zip), --trajectories DIR for Atlas trajectories/data and --consumption FILE for the [council WDI extract](../consumption/data/consumption.csv.gz). The first two sources download if absent. [Source hashes](sources.py) pin all inputs. The archive stays local. Derived legal tables credit UNESCO Institute for Statistics, Sustainable Development Goal 4, February 2026 and follow the archive's [CC BY-SA 3.0 IGO](https://creativecommons.org/licenses/by-sa/3.0/igo/) terms. This study calculated changes and comparisons independently.
