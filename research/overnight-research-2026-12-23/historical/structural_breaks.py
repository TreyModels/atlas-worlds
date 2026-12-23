import csv,json,collections,statistics,random,math
from pathlib import Path
root=Path(__file__).parent/'anchors';meta=json.load(open('/Users/treymenefee/atlas-work-2026-11-23/lead_verify/mirror/data/data/meta.json'));valid={c for c,v in meta.items() if len(c)==3 and v.get('region','').strip()!='Aggregates'};results={};rng=random.Random(209174)
def slope(rows):
 x=[r[0] for r in rows];y=[r[1] for r in rows];mx=statistics.mean(x);my=statistics.mean(y);den=sum((a-mx)**2 for a in x);return sum((a-mx)*(b-my) for a,b in zip(x,y))/den if den else None
for file in sorted(root.glob('*.csv')):
 countries=collections.defaultdict(dict)
 for r in csv.DictReader(file.open()):
  try:
   c=r['Code'];y=int(r['Year']);v=float(list(r.values())[3]);
   if c in valid and math.isfinite(v):countries[c][y]=v
  except (ValueError,KeyError):pass
 blocks=[]
 for c,vals in countries.items():
  a=sorted((t,v) for t,v in vals.items() if 1900<=t<=1949);b=sorted((t,v) for t,v in vals.items() if 1950<=t<=1970)
  if len(a)<3 or len(b)<3 or a[-1][0]-a[0][0]<20 or b[-1][0]-b[0][0]<10:continue
  sa=slope(a);sb=slope(b);blocks.append({'code':c,'region':meta[c].get('region','').strip(),'n_pre':len(a),'n_post':len(b),'pre_slope':sa,'post_slope':sb,'difference':sb-sa,'sign_reversal':sa*sb<0})
 if not blocks:results[file.name]={'status':'inconclusive','reason':'No country meets both period coverage and span criteria','blocks':[]};continue
 diff=[r['difference'] for r in blocks];boot=[]
 for z in range(2000):boot.append(statistics.mean(rng.choice(diff) for _ in diff))
 boot.sort();results[file.name]={'status':'complete','countries':len(blocks),'regional_counts':dict(collections.Counter(r['region'] for r in blocks)),'pre_slope_median':statistics.median(r['pre_slope'] for r in blocks),'post_slope_median':statistics.median(r['post_slope'] for r in blocks),'mean_slope_difference':statistics.mean(diff),'bootstrap_95_percentile':[boot[49],boot[1949]],'sign_reversals':sum(r['sign_reversal'] for r in blocks),'blocks':blocks}
Path('structural_breaks.json').write_text(json.dumps({'seed':209174,'replicates':2000,'definitions':'Per-country linear slope 1900–1949 versus 1950–1970, at least 3 points and respective span >=20 and >=10 years; country bootstrap on paired slope differences. Report descriptive period change, not statistically identified break date.','limitations':'Historical benchmarks reconstructed, sometimes using later info; model slope assumption and selected country coverage; regional dependence and historical source vintages unaccounted.' ,'series':results},indent=2)+'\n')
for k,v in results.items():print(k,v['status'],v.get('countries'),v.get('sign_reversals'),v.get('mean_slope_difference'),v.get('bootstrap_95_percentile'))
