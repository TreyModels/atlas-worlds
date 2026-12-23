"""Compare complete legacy multiverse outputs to the frozen published table."""
import csv,json,math
import numpy as np
from pathlib import Path
p=Path(__file__).resolve().parent
old={(r['x'],r['y']):r for r in csv.DictReader(open(p.parent/'grouping_sensitivity/archived_edge_table.csv'))}
rows=[r for r in csv.DictReader(open(p/'summary_outcomes_cells_final.csv')) if r['variant']=='legacy all eligible CR0' and r['trend']=='1']
het={(r['x'],r['y'],r['measure']):r for r in csv.DictReader(open(p/'heterogeneity_outcomes_cells_final.csv')) if r['variant']=='legacy_all_CR0'}
fields={'real_share':'share_TR','random_mean':'null_TR_mean','emp_p_up':'emp_p_up_TR','emp_p_down':'emp_p_dn_TR','q_BH_separate_FE':'q_up_BH272','both_real':'share_both','both_emp_p_up':'emp_p_up_both','both_q_BH272':'q_upB_BH272'}
res={}
for new,prior in fields.items():
 pairs=[]
 for r in rows:
  try:
   a=float(r[new]);b=float(old[(r['x'],r['y'])][prior]);
   if math.isfinite(a) and math.isfinite(b):pairs.append((abs(a-b),r['x'],r['y']))
  except (ValueError,KeyError):pass
 res[new]={'compared':len(pairs),'max_abs_difference':max(pairs) if pairs else None}
for measure,col in [('heterogeneity_Q','het_Q_rate_TR'),('sign_flip','flip_rate_TR')]:
 pairs=[]
 for key,r in old.items():
  try:
   a=float(het[(*key,measure)]['real_rate']);b=float(r[col]);
   if math.isfinite(a) and math.isfinite(b):pairs.append((abs(a-b),*key))
  except (ValueError,KeyError):pass
 res[measure]={'compared':len(pairs),'max_abs_difference':max(pairs) if pairs else None}
for measure,new,col in [('heterogeneity_Q','emp_p_up','emp_p_Q_up'),('sign_flip','emp_p_up','emp_p_flip_le')]:
 pairs=[]
 for key,r in old.items():
  try:
   a=float(het[(*key,measure)][new]);b=float(r[col]);
   if math.isfinite(a) and math.isfinite(b):pairs.append((abs(a-b),*key))
  except (ValueError,KeyError):pass
 res[measure+'_tail']={'compared':len(pairs),'max_abs_difference':max(pairs) if pairs else None}
meta=json.load(open(p/'metadata_outcomes_0.json'))
res['reference_sign_changed']=[{'spec':spec,'legacy':a,'joint':b} for spec,a,b in zip(meta['specs'],meta['reference_old'],meta['reference_joint']) if a!=b]
draws=sorted(int(np.load(f)['draw']) for f in (p/'draws_outcomes').glob('*.npz'))
status=json.load(open(p/'summary_outcomes_final.json'))['status_counts']
res['draw_validation']={'count':len(draws),'expected_ids':draws==list(range(401)),'fit_slots':sum(status.values()),'expected_fit_slots':401*179*544,'status_counts':status}
res['sign_flip_label_note']='Archive field emp_p_flip_le is mislabeled: analyse400.py computes p_F = emp_p(FR, nF, up); its n_draws_flip_le_real counts the opposite inequality.'
res['rows']=len(rows)
assert len(rows)==272 and res['draw_validation']['expected_ids'] and sum(status.values())==401*179*544
(p/'verification_final.json').write_text(json.dumps(res,indent=2)+'\n')
print(json.dumps(res,indent=2))
