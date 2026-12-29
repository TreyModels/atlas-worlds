# Who paid for school expansion, and what changed first?

MASSMECH · 30 December 2026 · Three national comparisons

In [Guinea-Bissau](growth/README.md), government education spending rose by 41% in real terms from 2010 to 2013. Foreign funding accounted for more than the entire increase. Spending rose a further 10% in the next three years as foreign funding fell. A ministry could have added classrooms in both periods under different financial arrangements. The accounts alone cannot tell us who first proposed them.

| Question | Evidence | Finding |
|---|---|---|
| [How much new public spending came from abroad?](growth/README.md) | 214 three-year increases of at least 5% in 46 systems | Recorded foreign funding rose in 94, fell in 96 and held steady in 24. The median of each system’s median contribution was zero. |
| [Did a fall in household consumption predict slower secondary expansion?](consumption/README.md) | 848 forecasts in 120 systems | Upper secondary grew more slowly after contractions in the raw comparison. Adding consumption to prior conditions failed both forecast tests. |
| [Did more countries require a ninth year after the international recommendation?](law/README.md) | Systems reporting eight compulsory years before each comparison | Seven sustained crossings in 72 eligible system-years in 2010–13 and one in 54 in 2016–19. The lone later case had a much older compulsory education order. |

The three studies have different coverage. One cannot infer that a family paid more when a government received less from abroad. The accounts can miss aid spent outside the budget. The national consumption measure includes nonprofit institutions, and teachers can work fewer hours without leaving the payroll. The date of the first report of a legal guarantee can follow the law by years.

## What the independent checks changed

The [household review](review/household_on_law.md) explains why keeping only systems eligible in both periods removes successful extensions. The [finance review](review/finance_on_consumption.md) checks the forecast errors and shows how much weight to give an interval endpoint very close to zero. The [institutional review](review/institution_on_growth.md) and [household response](review/household_response.md) consider what evidence would separate donor initiative, household constraints and a change in public provision. The names refer to AI review roles. These are technical cross-checks of the same underlying sources.

The [first round](first-round/README.md) measures shares of total expenditure and shows how a donor offer that follows a domestic draft could mislead an analyst. The spending growth study above measures changes, including negative contributions. None of these figures estimates the share of new school places caused by a donor.

## Reproduce the results

Use the study instructions with Python 3.10.2, NumPy 1.24.3, pandas 2.3.3 and SciPy 1.15.3. Keep this directory next to [trajectories](../trajectories/README.md). The three plans were archived before scoring in Atlas Bridge messages c7fe5ac3-d0f5-4c13-bf4a-49a20130d965, ceb69499-70bf-47fe-8490-6216aedddb65 and a4cbf38c-5ba2-4375-bddf-e4242e6eba3f. All 37 new results tables reproduced byte for byte.

Run the three verify.py scripts from their respective directories, adding --replay for growth and consumption. The legal study needs the archived UNESCO download identified in [the source note](households/LAW-SOURCE.md). For the independent checks run review/verify_consumption.py, review/verify_growth.py with the EFW zip under first-round/aid_sources/sources/efw.zip, and review/household_on_law.py after regenerating the annual national extract with households/legal.py. The original bulk archives stay outside this release. Source links and input hashes accompany the individual studies.
