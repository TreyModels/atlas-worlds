# Could staffing remain higher after a temporary rise in enrolment?

Suppose two primary systems each start with 10,000 pupils. Three years later one has 11,000 and the other 9,000. Both return to 10,000 in year six. The first system could still have more teachers because it retained the staff it needed at the peak. The same difference would appear if schools simply based their staffing on enrolment three years earlier, taking just as long to add and to release staff.

To distinguish the two explanations we would need to see how staffing changed after the delay had run its course. We considered two separate histories in the same system, one with a peak and one with a trough. We would check the three preceding years and follow enrolment for three more years after it returned to its initial level. A difference that lasted through year nine would challenge this particular three-year delay. It could still reflect a longer delay or an underlying trend.

## How much of that comparison is possible?

We stopped after checking the available records. The table counts systems with the necessary reports in years −3, 0, 3, 6 and 9. The last column requires two periods that share no years. Each history occupies 13 calendar years. Only 2000–12 and 2013–25 fit side by side in the archive.

| Level | Periods | Systems | Systems with two separate periods |
|---|---:|---:|---:|
| Primary | 623 | 88 | 9 |
| Lower secondary | 296 | 48 | 2 |
| Upper secondary | 314 | 49 | 2 |
| Tertiary | 448 | 62 | 1 |

These are upper limits before checking whether enrolment changed in opposite directions, returned to its starting level, or followed comparable trends. A third separate period of steady enrolment for comparison cannot fit. After seeing the coverage I decided the available histories were too few for a cross-national comparison of this kind. I left the directions of change unexamined.

## Data and verification

Use the [November 2026 UIS OPRI archive](https://download.uis.unesco.org/bdds/202611/OPRI.zip) and the [217 systems](../guarantees/systems.txt) in the earlier comparison. The scripts require positive, unflagged reports of enrolment and teachers plus a positive official age population, either unflagged or consistently marked as a national estimate. Each series must keep the same named source at the specified dates. Require a stable, positive, unflagged entry age and duration throughout each history at school levels. No corresponding fixed duration was available for tertiary education. An unflagged value can still be an estimate.

The [inventory](inventory.txt) includes shorter and annual alternatives considered at the same time. The [independent count](check.txt) checks the five dates above. With Python 3.10 or later run the following commands here.

```sh
python3 -B inventory.py /path/to/OPRI.zip >inventory.txt
python3 -B check.py /path/to/OPRI.zip >check.txt
```

Source UNESCO Institute for Statistics. Calculations from the published national tables under [CC BY-SA 3.0 IGO](https://creativecommons.org/licenses/by-sa/3.0/igo/).
