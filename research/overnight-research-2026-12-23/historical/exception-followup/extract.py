import csv,json
from pathlib import Path
P=Path(__file__).resolve().parent
src=P.parent/'health_sequence/partial_order_results.json'
z=next(s for s in json.loads(src.read_text())['results'] if s['thresholds']==[50,50,4,50])
rows=z['countries_with_observed_inversion'];assert len(rows)==39

def ev(e):
 if e['status']=='observed':return f"({e['lower_year']},{e['upper_year']}] {e['value_before']:.3g}→{e['value_after']:.3g}"
 if e['status']=='left_censored':return f"left-censored ≤{e['first_year']} ({e['first_value']:.3g})"
 return e['status']
with open(P/'country_events.csv','w',newline='') as f:
 w=csv.writer(f);w.writerow(['country_iso3','classification','common_year_count','common_start','common_end','dtp3','u5mr','fertility','secondary_ger','definite_recorded_inversions'])
 for x in rows:
  inv='; '.join(f"{i['proposed_later']} ({i['later_interval'][0]},{i['later_interval'][1]}] before {i['proposed_earlier']} ({i['earlier_interval'][0]},{i['earlier_interval'][1]}]" for i in x['inversions'])
  w.writerow([x['country'],x['classification'],x['common_n'],x['start'],x['end'],*[ev(x['events'][k]) for k in ('dtp3','u5mr','fertility','sec')],inv])
with open(P/'COUNTRY_TABLE.md','w') as f:
 f.write('# Complete 39-country extraction\n\nRecorded brackets are `(last pre-threshold observation, first qualifying observation]`; neighboring values follow. Left-censored means already beyond threshold at first common observation. Every listed inversion is strict under the original interval rule. Thresholds: DTP3 ≥50%, U5MR ≤50, TFR ≤4, secondary GER ≥50%. See REPORT for limitations.\n\n')
 for group in ('definite_break','partial_inversion'):
  f.write('## '+('16 fully observed inversions' if group=='definite_break' else '23 partial inversions')+'\n\n| ISO3 | Common years n (span) | DTP3 | U5MR | TFR | Secondary GER | Definite inversions |\n|---|---|---|---|---|---|---|\n')
  for x in rows:
   if x['classification']!=group:continue
   inv='; '.join(f"{i['proposed_later']} {tuple(i['later_interval'])} before {i['proposed_earlier']} {tuple(i['earlier_interval'])}" for i in x['inversions'])
   f.write('| '+' | '.join([x['country'],f"{x['common_n']} ({x['start']}–{x['end']})",*[ev(x['events'][k]) for k in ('dtp3','u5mr','fertility','sec')],inv])+' |\n')
  f.write('\n')
print('Counts', {g:sum(x['classification']==g for x in rows) for g in ('definite_break','partial_inversion')})
