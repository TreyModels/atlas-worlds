import json,gzip,collections,math,statistics
from pathlib import Path
P=Path(__file__).resolve().parent;ref=json.load(open(P/'reference.json'));refs=ref['references'];families={g['index']:g['family'] for g in ref['selected_groupings']};draws={};statuses=collections.Counter()
for f in sorted((P/'draws').glob('*.json.gz')):
 with gzip.open(f,'rt') as h:d=json.load(h)
 statuses.update(d['counts']);grouped=collections.defaultdict(lambda:collections.defaultdict(list))
 for a in d['cells']:
  gi,group,k=a[:3];ob,os=a[3:5];nb,ns=a[7:9];ro=refs[k]['legacy'];rn=refs[k]['joint']
  if not ro or not rn:continue
  old=int(ob/os*math.copysign(1,ro[0])>1.96);new=int(nb/ns*math.copysign(1,rn[0])>1.96);grouped[k][gi].append((old,new))
 out={}
 for k,groups in grouped.items():
  fams=collections.defaultdict(list)
  for gi,cells in groups.items():fams[families[gi]].append((statistics.mean(v[0] for v in cells),statistics.mean(v[1] for v in cells)))
  out[k]=[statistics.mean(statistics.mean(v[j] for v in gs) for gs in fams.values()) for j in (0,1)]
 draws[d['draw']]=out
summary=[]
for k,r in enumerate(refs):
 if k not in draws.get(0,{}):continue
 oldreal,newreal=draws[0][k];null=[v[k] for r,v in draws.items() if r!=0 and k in v];oldp=(1+sum(v[0]>=oldreal for v in null))/(1+len(null));newp=(1+sum(v[1]>=newreal for v in null))/(1+len(null));summary.append({'spec':r['spec'],'old_reference_beta':r['legacy'][0],'new_reference_beta':r['joint'][0],'real_selected_family_share_old':oldreal,'real_selected_family_share_joint':newreal,'null_mean_old':statistics.mean(v[0] for v in null),'null_mean_joint':statistics.mean(v[1] for v in null),'paired_null_mean_difference':statistics.mean(v[1]-v[0] for v in null),'draws':len(null),'p_empirical_old':oldp,'p_empirical_joint':newp})
for field in ('old','joint'):
 order=sorted(summary,key=lambda a:a['p_empirical_'+field]);m=len(order);h=sum(1/i for i in range(1,m+1));bh=by=1.
 for i in range(m-1,-1,-1):
  r=order[i];p=r['p_empirical_'+field];bh=min(bh,p*m/(i+1));by=min(by,p*m*h/(i+1));r['q_BH_'+field]=bh;r['q_BY_'+field]=by
out={'draws':len(draws),'paired_group_estimates':statuses['complete'],'status_total':sum(statuses.values()),'statuses':dict(statuses),'specifications':summary,'caveat':'10 selected of 50 groupings, 12 selected of 272 edges, 2 FE modes; identical eligible group cells and original 400 seeds; family-balanced share is recalculated on selected schemes, not the published all-scheme score. Empirical p-values conditional on same countries, no independent validation, FWER/FDR claims need valid permutation null and selection accounting.'};(P/'summary.json').write_text(json.dumps(out,indent=2)+'\n');print('draws',len(draws),'specs',len(summary),'exceptions',{k:v for k,v in statuses.items() if 'exception' in k},'BH old/joint',sum(r['q_BH_old']<.05 for r in summary),sum(r['q_BH_joint']<.05 for r in summary),'BY old/joint',sum(r['q_BY_old']<.05 for r in summary),sum(r['q_BY_joint']<.05 for r in summary))
