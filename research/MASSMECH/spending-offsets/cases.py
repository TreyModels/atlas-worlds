"""List the original pairs along with monetary changes, including gaps."""
from pathlib import Path
import pandas as pd
D=Path(__file__).resolve().parent
names={'AUT':'Austria','BEL':'Belgium','DEU':'Germany','ESP':'Spain','HUN':'Hungary','IRL':'Ireland','ISL':'Iceland','EST':'Estonia','LTU':'Lithuania','NOR':'Norway','ROU':'Romania'}
d=pd.read_csv(D/'linked_cases.csv')
def formatnum(x,percentage=False):
    return (f'{x:+.2f}'.replace('-','−')+('%' if percentage else '')) if pd.notna(x) else '—'
out=['''# All fourteen original comparisons

The first two changes are percentages of each payer’s original real spending per resident. Government comes from UIS and household purchases from Eurostat. The primary household measure includes pre-primary. Their amounts cannot be combined. The next two changes are direct payments to institutions per resident, in the same constant 2015 PPP dollars. The last column gives the percentage change in the OECD reported total from all sources. A dash marks a missing or excluded comparison. A total can be reported even when one payer is missing.

| Level | Country and dates | Original government | Original households | Direct government ($) | Direct household ($) | OECD total |
|---|---|---:|---:|---:|---:|---:|''']
for r in d.itertuples():
    out.append('| '+' | '.join([r.stage.title(),f'{names[r.code]} {r.start}–{r.end}',formatnum(r.government,True),formatnum(r.household,True),
        formatnum(r.oecd_dg),formatnum(r.oecd_dh),formatnum(r.oecd_total_only_growth,True)])+' |')
out.append('''
## How large would household spending have had to be?

I asked what initial household share of the two payers’ combined spending would be enough to offset a public cut if the original growth rates applied to a comparable account. This hypothetical calculation cannot recover a missing payment. The direct-payments columns above answer a separate question about money that actually reached institutions.

| Country and dates | Level | Household share required |
|---|---|---:|''')
for r in d[d.government<0].itertuples():
    value=f'{100*r.share_needed:.2f}%' if pd.notna(r.share_needed) else 'Impossible. Both fell.'
    out.append(f'| {names[r.code]} {r.start}–{r.end} | {r.stage.title()} | {value} |')
out.append('''
See [all original data](original.csv), [links to comparable payments](linked_cases.csv) and [the earlier and later windows](availability.csv).''')
(D/'cases.md').write_text('\n'.join(out)+'\n')
