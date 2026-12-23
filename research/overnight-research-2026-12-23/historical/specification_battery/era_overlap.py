import json
from pathlib import Path
P=Path(__file__).resolve().parent;src=(P/'grid.py').read_text().split('start=time.time();limit=')[0];ns={'__file__':str((P/'grid.py').resolve())};exec(compile(src,'grid_prefix','exec'),ns);g=ns['g'];out={}
for x in ['sec','lsc','prm_cmp','ter','gpi_sec','gpi_ter','mys_total','mys_female']:
 r=g['build_rows']('fertility',x,0,'C');early={(int(c),int(t+10)) for c,t in zip(r['iso'],r['year']) if 1960<=t<1990};late={(int(c),int(t)) for c,t in zip(r['iso'],r['year']) if 1990<=t<2024};out[x]={'early_endpoint_country_years':len(early),'late_baseline_country_years':len(late),'shared_early_endpoint_late_baseline':len(early&late)}
(P/'era_overlap.json').write_text(json.dumps({'series':out,'interpretation':'Same fertility observation can be the earlier change outcome endpoint and a later change starting value; the year-window test is not a clean held-out time partition.'},indent=2)+'\n');print(out)
