import csv,json,collections
from pathlib import Path
p=Path(__file__).resolve().parent;j=json.load(open(p/'results.json'));rows=j['results'];summary={}
for mode in ('current_level','forward_level','decade_change'):
 for off in (-5,0,5,10):
  z=[x for x in rows if x['outcome']==mode and x['offset']==off and x['result']];summary[f'{mode}|{off}']={'estimable':len(z),'negative':sum(x['result']['beta']<0 for x in z),'negative_country_nominal':sum(x['result']['beta']<0 and x['result']['country_p'] is not None and x['result']['country_p']<.05 for x in z),'negative_country_BH':sum(x['result']['beta']<0 and x['country_p_BH'] is not None and x['country_p_BH']<.05 for x in z),'negative_country_BY':sum(x['result']['beta']<0 and x['country_p_BY'] is not None and x['country_p_BY']<.05 for x in z)}
flat=[]
for x in rows:
 r=x['result'] or {};flat.append({k:v for k,v in x.items() if k!='result'}|r)
fields=sorted({k for r in flat for k in r});
with open(p/'cells.csv','w',newline='') as f:
 w=csv.DictWriter(f,fieldnames=fields);w.writeheader();w.writerows(flat)
obj={'attempts':len(rows),'status_counts':dict(collections.Counter(x['status'] for x in rows)),'summary':summary,'method':j['timing'],'family':j['family'],'caveat':j['caveat']};(p/'summary.json').write_text(json.dumps(obj,indent=2)+'\n');print(json.dumps(obj))
