"""Compact view of the entire eligible sample, including missing endpoints."""
from pathlib import Path
import pandas as pd
from spells import HERE,STAGES
z=pd.read_csv(HERE/'pay_paths.csv')
rows=['# All first falls in the monthly pay ratio','',
      'Each line is the first qualifying fall in that country and broad education band. Year 0 comes just before the fall. The premium column compares the two employee groups in year 3. It gives the percentage by which the higher group earned more. A negative value means it earned less. The path column covers years 4 to 6. Low means all three years met the original cutoff. Recovery means at least one year reached two log points below the pre-fall average or higher. Partial means at least one year cleared the original cutoff without a recorded recovery. Unknown means some years were missing and none of the observed years crossed the cutoff.','',
      'Each pair of spending changes compares year 6 first with year 3 and then with year 0. Units are percent in real terms. A dash marks a missing comparison. The Eurostat measure and government expenditure are per resident. The UIS household measure is per student. [Timing and measurement](README.md) · [Machine-readable rows](pay_paths.csv)']
def fmt(a):
    if pd.isna(a):return '—'
    return ('0.0%' if abs(a)<.05 else f'{a:+.1f}%').replace('-','−')
for stage,label in zip(STAGES,['Basic versus less than basic','Intermediate versus basic','Advanced versus intermediate']):
    rows.extend(['','## '+label,'','| Country code | Year 0 | Premium in year 3 | Path | Household | Government | Household per student |',
                                  '|---|---:|---:|---|---:|---:|---:|'])
    for code,g in z[z.stage==stage].groupby('code'):
        a=g.iloc[0];q=g.set_index('outcome')
        p={'low_all':'Low','observed_recovery':'Recovery','above_cutoff':'Partial','incomplete':'Unknown'}[a.pay_path]
        v=[fmt(q.loc[k,'after'])+' / '+fmt(q.loc[k,'net']) for k in ['household','government','student']]
        rows.append(f'| {code} | {a.t} | {fmt(100*(a.absolute_ratio-1))} | {p} | '+' | '.join(v)+' |')
(HERE/'countries.md').write_text('\n'.join(rows)+'\n')
