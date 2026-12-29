# Who could hire a teacher and who could set the salary?

In Lithuania the school chose the teacher. The central government set the salary level. Local authorities allocated resources for teaching staff under rules set by the central government. The school decided how to use its staff resources. In Japan, the regional level made all four decisions.

Both descriptions come from the [OECD survey of decision making in public lower secondary education](https://www.oecd.org/en/publications/education-at-a-glance-2018_eag-2018-en/full-report/component-38.html) for 2016–17. I compared the four entries for each of the 38 jurisdictions with complete information. Ten more had at least one missing answer. The Belgian communities and the parts of the United Kingdom that replied retain their separate entries.

## Schools had more say over whom to hire than over salaries

Of the **18 jurisdictions** that placed hiring at the school level, only **five** also placed salary decisions there. Seven put pay at another single level, five central, one state and one local. The remaining six reported multiple levels for pay. Reading the comparison in reverse, all five jurisdictions that assigned salary decisions to schools also assigned hiring to schools.

The survey distinguished decision authority from discretion. Seven of the 18 allowed schools to hire with full autonomy, nine placed them within a framework and two required consultation. Of the seven with full hiring autonomy, three put salary decisions at school level, three elsewhere and one at multiple levels. Of the five with school-level salary decisions, four reported a framework for pay and one reported full autonomy.

| Compared with the level that hired teachers | Same single level | Different single levels | Multiple levels in at least one decision |
|---|---:|---:|---:|
| Fixing teacher salary levels | 12 | 15 | 11 |
| Allocating resources to schools for teachers | 13 | 20 | 5 |
| Using resources in schools for staff | 27 | 7 | 4 |

The difference between receiving resources and using them was particularly clear in the 18 jurisdictions where schools hired teachers. Fifteen placed allocation for teachers at another single level. Seventeen placed the use of staff resources at school level. The latter question covers staff more broadly.

In Austria, Iceland, Ireland, the Slovak Republic, the Flemish Community of Belgium and Lithuania, schools hired teachers while another level or levels set pay and allocated resources. In each of the six, the survey assigned each of these two decisions to a single level outside the school. **No jurisdiction reported the school as the sole level for all four decisions.** Where several levels took part we cannot tell from this classification how much authority each had.

## What the staffing series leaves open

A ministry can approve a salary scale while a board selects a teacher and a local authority controls the money for the post. A national increase in teacher numbers cannot tell us which decision changed. The [earlier staffing comparison](../stage_staff/README.md) follows the balance of teachers across two stages. This survey describes who held authority in one stage in one school year. It supplies no dates of appointments. Even a common level may comprise several offices or a network of schools.

## Verification

I used [OECD, Education at a Glance 2018, Tables D6.6a and D6.8](https://doi.org/10.1787/888933805857). Each row in the [classification](classification.csv) gives the source rows. The [inventory](INVENTORY.md) records the workbook digest and columns. The [plan](PLAN.md) followed inspection of the published chapter, possible categories and coverage, and preceded our joint tabulation. The [tables](tables.csv) give all combinations, including the reverse comparisons. Consultations over salaries in Italy and the US and over two resource items in Greece leave the other party unspecified. We retained the level and mode for those decisions.

In the code, `full` means autonomy, `consult` means after consultation and `rules` means within a framework. A named rule setter or consulted authority appears in the detail column. `multi` denotes multiple levels. `other` retains the OECD residual mode. The calculations give each jurisdiction one entry. No sampling model is imposed on this group of respondents.

Download the [public workbook](https://statlinks.oecdcode.org/962018021P1T121.XLSX) and run in this directory with Python 3.10 and openpyxl 3.1.5. Compare the [main calculations](results.txt) and [independent tabulation](check.txt). The raw workbook remains with the OECD. These classifications and comparisons are our own.

```sh
python3 -B compare.py 962018021P1T121.XLSX > results.txt
python3 -B check.py 962018021P1T121.XLSX > check.txt
```
