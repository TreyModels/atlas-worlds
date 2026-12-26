"""Within-pair changes in annual GDP growth differences, percentage points."""
from pathlib import Path
import pandas as pd

root = Path(__file__).resolve().parent
pairs = pd.read_csv(root.parents[1]/'spending-growth-dec26/pairs.csv').query("variant=='main'").copy()
pairs['after_minus_during'] = pairs.diff_later10-pairs.diff_during5
pairs['after_minus_pre'] = pairs.diff_later10-pairs.diff_prior5
cols = ['stage','base','higher','comparison','diff_prior5','diff_during5','diff_later10',
        'after_minus_during','after_minus_pre']
assert pairs[cols].notna().all().all()
pairs[cols].to_csv(root/'budget_timing_pairs.csv',index=False)
rows = []
for stage,frame in pairs.groupby('stage'):
    flagged = frame[['higher','comparison']].isin(['UKR','IRN','LBN']).any(axis=1)
    for label,part in [('all',frame),('omit_three',frame[~flagged])]:
        rows.append(dict(stage=stage,sample=label,pairs=len(part),
                         countries=pd.unique(part[['higher','comparison']].values.ravel()).size,
                         after_advantage=part.diff_later10.median(),
                         after_minus_pre=part.after_minus_pre.median(),
                         after_minus_during=part.after_minus_during.median(),
                         widened_after=int(part.after_minus_during.gt(0).sum())))
out = pd.DataFrame(rows)
archive = pd.read_csv(root.parent/'budget_periods.csv').query("subset=='original'").set_index('stage')
for r in out.query("sample=='all'").itertuples():
    assert abs(r.after_advantage-archive.loc[r.stage,'median_after10']) < .00001
out.to_csv(root/'budget_timing_summary.csv',index=False)
print(out.to_string(index=False))
