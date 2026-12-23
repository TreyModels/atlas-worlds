import json,csv,gzip,collections
from pathlib import Path
P=Path(__file__).resolve().parent;src=(P/'grid.py').read_text().split('start=time.time();limit=')[0];ns={'__file__':str((P/'grid.py').resolve())};exec(compile(src,'grid_prefix','exec'),ns);g=ns['g'];focus={'sec','lsc','prm_cmp','ter','gpi_sec','gpi_ter','mys_total','mys_female'};base={};domain=[]
with gzip.open(P/'cells.csv.gz','rt') as f:
 for r in csv.DictReader(f):
  if r['outcome']!='fertility' or r['predictor'] not in focus:continue
  key=(r['predictor'],r['fe'],r['control'],r['mode']);si=int(r['sample'])
  if si==0:base[key]=r
  elif 3<=si<10:domain.append((key,r,g['SAMPLES'][si][0]))
out=[]
for key,r,region in domain:
 if key not in base:continue
 b=base[key];a=float(b['beta']);z=float(r['beta']);out.append({'predictor':key[0],'fe':key[1],'control':key[2],'mode':key[3],'region':region,'beta_full':a,'beta_region':z,'p_region':float(r['p_CR1_t']),'countries':int(r['countries']),'same_sign':a*z>0,'negative_sig_region':z<0 and float(r['p_CR1_t'])<.05})
summ={}
for mode in ['level','change']:
 rr=[r for r in out if r['mode']==mode];summ[mode]={'estimable_region_spec_cells':len(rr),'same_sign_as_full':sum(x['same_sign'] for x in rr),'negative_sig_region':sum(x['negative_sig_region'] for x in rr)}
(P/'region_domains.json').write_text(json.dumps({'summary':summ,'cells':out,'caveat':'Region-specific estimates versus overlapping full-sample estimate, not independent holdout or prediction; multiple tests unadjusted, CR1/t, small numbers of countries and changing source coverage.'},indent=2)+'\n');print(summ)
