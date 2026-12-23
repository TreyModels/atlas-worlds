import csv,gzip,json,math,statistics,collections
from pathlib import Path
P=Path(__file__).resolve().parent;D=collections.defaultdict(list);parts=set();status=collections.Counter();files=sorted((P/'chunks').glob('*.json.gz'))
for f in files:
 with gzip.open(f,'rt') as h:x=json.load(h)
 parts.update(x['partitions'])
 for part,var,mode,c in x['rows']:
  D[(var,mode)].append((part,c));status.update(c)
archive={r['predictor']:r for r in csv.DictReader(open(P/'archived_pair_table.csv')) if r['outcome']=='fertility'}
def ratio(v,num,den):
 a=[x.get(num,0) for _,x in v];b=[x.get(den,0) for _,x in v];total=sum(b)
 if not total:return None
 p=sum(a)/total;z=[aa-p*bb for aa,bb in zip(a,b)];se=statistics.stdev(z)/math.sqrt(len(z))/statistics.mean(b) if len(z)>1 and statistics.mean(b) else None
 return {'share':p,'algorithmic_MC_SE':se,'num':sum(a),'den':total,'partitions':len(v)}
out=[]
for (x,mode),v in sorted(D.items()):
 rr={'predictor':x,'mode':mode,'corrected_CR0':ratio(v,'negative_CR0','corrected_complete'),'corrected_CR1t':ratio(v,'negative_CR1t','corrected_complete')}
 if mode!='matched_level':
  rr['legacy_CR0']=ratio(v,'legacy_negative_CR0','legacy_eligible');rr['archived_reported_rounded']=float(archive[x]['transport_level_share' if mode=='original_level' else 'transport_change_share'])
 out.append(rr)
obj={'partitions':len(parts),'chunks':len(files),'rows':len(out),'status_counts':dict(status),'results':out,'method':'Pooled significant-negative group counts over 13,800 fixed-seed six-group partitions. Algorithmic Monte Carlo SE from partition-level ratio residuals; conditional on the same countries and model, not population or sampling uncertainty. Matched level uses change-compatible rows, though group-level estimability can differ by FE.','caveat':'Old support reproduces archived design except two new-vintage MYS series. CR1 uses country G−1 and full design rank, not common time shocks. Repeated partitions reuse countries; no independent transport evidence or causal claim.'};(P/'summary.json').write_text(json.dumps(obj,indent=2)+'\n');print('partitions',len(parts),'summary_rows',len(out),'exceptions',{k:v for k,v in status.items() if 'exception' in k})
for z in out:
 if z['mode']=='original_level':print(z['predictor'],'archive',z['archived_reported_rounded'],'legacy',round(z['legacy_CR0']['share'],4),'CR1t',round(z['corrected_CR1t']['share'],4))
