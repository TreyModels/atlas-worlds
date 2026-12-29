"""Pair stages at the same dates in archived aggregate receipts. Standard library only."""
from decimal import Decimal as D
from collections import defaultdict,Counter
from pathlib import Path
from hashlib import sha256
from statistics import mean
import csv,sys

root=Path(__file__).resolve().parent
source=Path(sys.argv[1]) if len(sys.argv)>1 else root.parent.parent/'spending-offsets'/'accounts'
file=source/'balanced_dates.csv'
assert sha256(file.read_bytes()).hexdigest()=='8d646826c2e7f3c127f6c5301e10d4f4f3c09753ca5df2b4a5334795acaef5cf'
assert sha256((root/'PLAN.md').read_bytes()).hexdigest()=='964809fe5d9c3f62f06734a41254108834fe3b8be57e57ac43aa0acf8bcdc45f'
def save(name,rows):
    with (root/name).open('w',newline='') as f:
        w=csv.DictWriter(f,rows[0].keys(),lineterminator='\n')
        w.writeheader()
        for r in rows:
            w.writerow({k:format(x,'.12g') if isinstance(x,(float,D)) else x for k,x in r.items()})
def truth(v):
    assert v in ('True','False')
    return int(v=='True')
def sign(v):return (v>0)-(v<0)
levels=['primary','secondary','tertiary']
pairs=[('secondary','tertiary'),('primary','secondary'),('primary','tertiary')]
data=defaultdict(dict)
with file.open() as f:
    for r in csv.DictReader(f):
        k=(r['source'],r['code'],int(r['start']),int(r['end']))
        assert k[0] in ('oecd','national') and k[3]-k[2]==3
        assert r['stage'] not in data[k] and truth(r['allfunds_three']) and truth(r['total_recorded'])
        assert all(D(r[p+i])>0 and r['flag_'+p+i]=='A' for p in 'ghz' for i in '01')
        data[k][r['stage']]=r
assert len(data)==146 and len(set(k[1] for k in data))==16
for k,g in data.items():
    assert set(g)==set(levels)
    assert ('national' if k[0]=='oecd' else 'oecd',*k[1:]) in data
    for v in ('strict_three','complete_three'):
        assert len({r[v] for r in g.values()})==1
for stage,total in zip(levels,[15,30,30]):
    assert sum(k[0]=='oecd' and D(g[stage]['dg'])<0 for k,g in data.items())==total
joint=[];events=[];totals=[];by_country=[];signs=[]
for (source,code,start,end),group in sorted(data.items()):
    for p,q in [('g','h'),('h','g')]:
        for a,b in pairs:
            left,right=group[a],group[b]
            x,y=sign(D(left['d'+p])),sign(D(right['d'+p]))
            info=dict(basis=source,declining=p,other=q,pair=a+'_'+b,code=code,start=start,end=end)
            joint.append(dict(**info,first_sign=x,second_sign=y,first_other_pct=D(left[q+'growth']),
                       second_other_pct=D(right[q+'growth']),opposite=int(x*y<0)))
            if x*y>=0:continue
            first,second=(left,right) if x<0 else (right,left)
            dp,dq=D(first['d'+p]),D(first['d'+q])
            diff=D(first[q+'growth'])-D(second[q+'growth'])
            lead=sign(diff) if abs(diff)>D('1e-8') else 0
            replacement=int(dq>0 and D(first['dsub'])>=0)
            if p=='g':assert replacement==(first['status']=='full')
            flag=any(truth(row[h+'_round_sensitive']) for row in [left,right] for h in 'gh')
            z=dict(**info,cut=first['stage'],increased=second['stage'],payer_pct_cut=D(first[p+'growth']),
                   payer_pct_other=D(second[p+'growth']),other_pct_cut=D(first[q+'growth']),
                   other_pct_other=D(second[q+'growth']),gap_pp=diff,lead=lead,payer_delta=dp,other_delta=dq,
                   other_rose=int(dq>0),lead_and_rose=int(dq>0 and lead==1),full=replacement,
                   total_rose=int(D(first['dtotal'])>0),total_pct=D(first['totalgrowth']),
                   strict_three=truth(first['strict_three']),complete_three=truth(first['complete_three']),
                   beyond_rounding=int(not flag),material=int(D(first[p+'growth'])<=-5))
            events.append(z)

for source in ['oecd','national']:
    for p in ['g','h']:
        for a,b in pairs:
            pair=a+'_'+b
            def belongs(r):return (r['basis'],r['declining'],r['pair'])==(source,p,pair)
            block=[r for r in joint if belongs(r)]
            assert len(block)==73
            for i in [-1,0,1]:
                for j in [-1,0,1]:
                    part=[z for z in block if z['first_sign']==i and z['second_sign']==j]
                    signs.append(dict(basis=source,declining=p,pair=pair,first=i,second=j,n=len(part),systems=len({r['code'] for r in part})))
            block=[r for r in events if belongs(r)]
            for label in ['all','first','strict_three','complete_three','beyond_rounding','material']:
                kept=[z for z in block if label in ('all','first') or z[label]]
                if label=='first':
                    first={}
                    for z in sorted(kept,key=lambda z:z['start']):
                        first.setdefault((z['code'],z['cut']),z)
                    kept=list(first.values())
                cross=sorted({r['code'] for r in kept if r['cut']==a}&{r['code'] for r in kept if r['cut']==b})
                for stage in (a,b):
                    info=dict(basis=source,declining=p,pair=pair,sample=label,cut=stage)
                    group=[r for r in kept if r['cut']==stage]
                    cells=defaultdict(list)
                    for r in group:cells[r['code']].append(r)
                    values=[]
                    for code,part in sorted(cells.items()):
                        wins=sum(r['lead']==1 for r in part)
                        values.append(D(wins)/len(part))
                        by_country.append(dict(**info,code=code,seen_both=int(code in cross),
                                                n=len(part),leads=wins,rate=values[-1],
                                                rises=sum(r['other_rose'] for r in part),full=sum(r['full'] for r in part)))
                    num=len(group)
                    rate=mean(values) if values else None
                    out=dict(**info,n=num,systems=len(cells),leads=sum(r['lead']==1 for r in group),
                             ties=sum(r['lead']==0 for r in group),system_rate=rate,systems_both=len(cross),
                             verdict='thin' if len(cells)<5 else 'above' if rate>D('.5') else 'not_above')
                    for f in ['other_rose','lead_and_rose','full','total_rose']:
                        out[f]=sum(r[f] for r in group)
                    totals.append(out)
                    if source=='oecd' and label=='all':
                        print(p,pair,stage,*[out[v] for v in ('n','systems','leads','ties','other_rose','lead_and_rose','full','total_rose','systems_both')],round(rate,4) if rate is not None else 'na',out['verdict'])
save('all_dates.csv',joint)
save('signs.csv',signs)
save('opposite.csv',events)
save('summary.csv',totals)
save('systems.csv',by_country)
