# Did governments extend the years of free schooling when they required pupils to stay longer?

Cabo Verde illustrates why comparing two changes can give a different answer from comparing two lengths. Between the reports for 2009 and 2010, compulsory primary and secondary schooling rose from six years to ten. The tuition guarantee also rose, from six years to eight. Both durations increased, but the new requirement was still two years longer than the guarantee.

More often, the guarantee was already long enough to match the new requirement or reached that length in the same report. The reverse was much less common. When the tuition guarantee increased, the previous requirement never matched its new length in the 67 comparable primary and secondary extensions.

## What the reports show

I counted an extension when a reported duration rose and remained at least that long the following year. For each extension I then took the new number of years and asked when the other duration first reached that number within the three reports. The last four columns add to the number of extensions. “Before” includes cases where the other duration had been that long for years.

| Level and duration extended | Extensions | Systems | Before | Same report | Next report | Still short |
|---|---:|---:|---:|---:|---:|---:|
| Primary and secondary, compulsory | 74 | 63 | 36 | 33 | 0 | 5 |
| Primary and secondary, tuition-free | 67 | 54 | 0 | 33 | 3 | 31 |
| Pre-primary, compulsory | 40 | 38 | 24 | 11 | 0 | 5 |
| Pre-primary, tuition-free | 41 | 37 | 1 | 11 | 2 | 27 |

The two primary and secondary durations rose in the same year in 39 of the 74 extensions of compulsory schooling. In six of those 39 the guarantee ended longer, in 32 it ended at the same length, and in Cabo Verde it ended shorter. The guarantee remained unchanged in the other 35 extensions. Five reports in all left a shorter guarantee, in Italy (2003), Viet Nam (2005), Cabo Verde (2010), Tonga (2014) and Switzerland (2015). The years identify the change in the series. They cannot date the passage of a law.

The distinction persists when systems receive equal weight. For each system I took the fraction of its extensions that left the other duration shorter in the year of change. The average was 7.1% when compulsory schooling increased and 53.5% when free schooling increased. Keeping only the first qualifying extension per system left 4 of 63 and 28 of 54 respectively. Holding the reported primary entrance age fixed gave 4 of 63 and 30 of 57 periods. More years may already have been free because governments set a longer horizon for the tuition guarantee. A head start in reported years does not show which policy was enacted first.

## Which reports were comparable?

I used 2000–25 reports for the 217 systems in the [Atlas frame](https://github.com/TreyModels/atlas-worlds/blob/3e609ddefc7de3d318f4d0ade20e40c9b410f544/research/MASSMECH/trajectories/data/panel.csv.gz). Both durations had to have the same known source for three consecutive years. The source and all six durations had to agree across two UNESCO Institute for Statistics (UIS) releases. This left 4,115 overlapping windows in 189 systems for primary and secondary together, and 4,089 in 187 systems for pre-primary. The main [counts](movements.csv) include no change, short-lived increases and cuts. The same windows serve both directions. One joint increase can appear in both rows.

Missing reports affect one side much more. In the November edition, the compulsory duration alone gave 111 retained primary and secondary extensions. In 34, the other series had a missing report. Three more windows differed between releases. Of all 111, the number with a prior guarantee as long as the new requirement could be as low as 36 or as high as 73. For the free duration, 67 of 68 extensions passed both checks. At most one of those 68 could have had such a long prior requirement. These [limits](bounds.csv) cannot account for extensions missing from the focal series itself.

The pre-primary comparison depends heavily on whether one counts reported zeros. UIS distinguishes a recorded nil from an inapplicable entry even though both can appear as zero. Excluding every window with a recorded nil leaves only eight pre-primary extensions of the requirement and three of the guarantee.

The [UIS definitions](METADATA.md) specify separate durations. Equal durations do not establish that the same grades were covered. Free tuition can leave families with costs for transport, materials or meals. The two editions also share historical sources. Their agreement cannot establish independent annual observation, the date of a reform or whether a school provided a place.

## Reproduction

The [plan](PLAN.md) was logged on Atlas Bridge as b2ac127f-6b7e-46d3-8a61-2562c1f0fb05 before scoring. The earlier [compulsory-year analysis](../law/README.md) had inspected some of the same reports. The five exceptions above are the full list in the main comparison. Cabo Verde illustrates the sole joint increase among them.

Run `python3 -B compare.py` using the included reports.csv and systems.txt. All scripts use the Python standard library. For a full rebuild, download the [November SDG](https://download.uis.unesco.org/bdds/202611/SDG.zip), [February SDG](https://download.uis.unesco.org/bdds/202602/SDG.zip) and [November OPRI](https://download.uis.unesco.org/bdds/202611/OPRI.zip) archives from UIS and the frame above. Save them under the following names. The collector checks the original file hashes.

```sh
python3 -B coverage.py November.zip panel.csv.gz > coverage.txt
python3 -B collect.py November.zip February.zip panel.csv.gz OPRI.zip
python3 -B compare.py
python3 -B replicate.py February.zip November.zip panel.csv.gz
```

The [inventory](INVENTORY.md) counts only unflagged cells. The main analysis adds valid NIL records. Windows and focal list availability and exclusions. The events file identifies all retained increases by sample, duration and system. The position file compares lengths on each date. The joint file crosses same-year movement with final length. Summary gives the sensitivity checks. A separate implementation checks the main results with decimal arithmetic.

Source UNESCO Institute for Statistics, February and November 2026. The derived national extracts and tables are distributed under [CC BY-SA 3.0 IGO](https://creativecommons.org/licenses/by-sa/3.0/igo/). UIS has not endorsed this analysis.
