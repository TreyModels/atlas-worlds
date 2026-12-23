import csv,gzip,json,collections
from pathlib import Path
P=Path(__file__).resolve().parent;focus={'sec','lsc','prm_cmp','ter','gpi_sec','gpi_ter','mys_total','mys_female'};D={}
with gzip.open(P/'cells.csv.gz','rt') as f:
 for r in csv.DictReader(f):
  if r['outcome']!='fertility' or r['predictor'] not in focus or r['sample'] not in ('1','2'):continue
  k=(r['predictor'],r['fe'],r['control'],r['mode']);D.setdefault(k,{})[r['sample']]=r
out=[]
for k,v in D.items():
 if '1' not in v or '2' not in v:continue
 a,b=v['1'],v['2'];x=float(a['beta']);y=float(b['beta']);out.append({'predictor':k[0],'fe':k[1],'control':k[2],'mode':k[3],'beta_1960_1989':x,'beta_1990_2023':y,'CR1_p_early':float(a['p_CR1_t']),'CR1_p_late':float(b['p_CR1_t']),'n_early':int(a['n']),'n_late':int(b['n']),'sign_change':x*y<0,'negative_both':x<0 and y<0,'negative_sig_both':x<0 and y<0 and float(a['p_CR1_t'])<.05 and float(b['p_CR1_t'])<.05})
summary={}
for mode in ('level','change'):
 z=[r for r in out if r['mode']==mode];summary[mode]={'paired_specs':len(z),'negative_both':sum(r['negative_both'] for r in z),'negative_sig_both':sum(r['negative_sig_both'] for r in z),'sign_changes':sum(r['sign_change'] for r in z)}
(P/'era_sensitivity.json').write_text(json.dumps({'summary':summary,'comparisons':out,'caveat':'Windows select predictor year t, not complete outcome period: 1960–1989 change outcomes extend through 1999, overlapping years with 1990–2023 predictor window. These are not clean temporal holdouts. Different country-year populations; p values unadjusted in this summary; dependent specifications.'},indent=2)+'\n');print(summary)
