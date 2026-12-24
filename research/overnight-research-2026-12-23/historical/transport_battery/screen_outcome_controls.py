"""Flag level regressions with outcome algebraically identical to a control."""
import csv,json
from pathlib import Path
p=Path(__file__).resolve().parent;j=json.load(open(p/'full_summary_final.json'));rows=list(csv.DictReader(open(p/'full_summary_final.csv')));flag=[r for r in rows if r['mode'] in ('original_level','matched_level') and r['outcome'] in ('urban','gdppc_log')];sums={k:sum(int(r.get(k) or 0) for r in flag) for k in ('corrected_complete','negative_CR0','negative_CR1t','legacy_eligible')};obj={'reason':'In these level models outcome equals an included baseline control. Exact projected outcome residual is zero; numerical coefficients, SEs and significance are not identified as a meaningful effect. Change outcomes are not identical to baseline controls.','flagged_pair_modes':len(flag),'flagged_raw_counts':sums,'corrected_complete_remaining':j['status_counts']['corrected_complete']-sums['corrected_complete'],'corrected_negative_CR1t_remaining':j['status_counts']['negative_CR1t']-sums['negative_CR1t'],'archive_discrepancy':'Legacy original-level estimates are especially numerically unstable where dependent variable is a control.','rows':[{'outcome':r['outcome'],'predictor':r['predictor'],'mode':r['mode'],'corrected_complete':r.get('corrected_complete')} for r in flag]};(p/'outcome_control_screen.json').write_text(json.dumps(obj,indent=2)+'\n')
for r in rows:
 r['outcome_identical_control']=str(int(r['mode'] in ('original_level','matched_level') and r['outcome'] in ('urban','gdppc_log')))
 if r['outcome_identical_control']=='1':
  for key in ('corrected_CR0_share','corrected_CR0_MC_SE','corrected_CR1t_share','corrected_CR1t_MC_SE'):r[key]=''
fields=list(rows[0]);
with open(p/'full_summary_screened.csv','w',newline='') as f:
 w=csv.DictWriter(f,fieldnames=fields);w.writeheader();w.writerows(rows)
print(json.dumps({k:v for k,v in obj.items() if k!='rows'},indent=2))
