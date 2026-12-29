"""Mira's independent replay of the six compulsory duration cells, standard library."""
import collections,csv,statistics,hashlib,sys
from pathlib import Path
r=Path(__file__).resolve().parent.parent
file=Path(sys.argv[1]) if len(sys.argv)>1 else r/'households/national_law.csv'
assert hashlib.sha256(file.read_bytes()).hexdigest()=='8f1dfe9dc1532ad83df273eb0ea59c77771ae9a7097b2bc91309094eddbf0b5c'
read=lambda p:list(csv.DictReader(p.read_text().splitlines()))
v={(x['COUNTRY_ID'],int(x['YEAR'])):float(x['VALUE']) for x in read(file) if x['INDICATOR_ID']=='YEARS.FC.COMP.1T3' and not x['QUALIFIER'] and x['VALUE']}
countries=sorted({c for c,t in v})
reported={(int(x['k']),int(x['first'])):x for x in read(r/'law/results/cells.csv') if x['check']=='primary'}
changes=[];common=[]
for k in [8,9,10]:
    means=[]
    for first in [2010,2016]:
        q=collections.defaultdict(list)
        hits=[]
        for c in countries:
            for t in range(first,first+4):
                if v.get((c,t-1))!=k-1 or (c,t) not in v or (c,t+1) not in v:continue
                success=min(v[c,t],v[c,t+1])>=k
                q[c].append(int(success))
                if success:hits.append((c,t))
        m={c:100*statistics.mean(events) for c,events in q.items()}
        means.append(m)
        a=reported[k,first]
        assert len(q)==int(a['systems']) and sum(map(len,q.values()))==int(a['eligible']) and len(hits)==int(a['sustained'])
        assert abs(statistics.mean(m.values())-float(a['system_pct']))<1e-7
        print(k,first,len(q),sum(map(len,q.values())),hits)
    before,after=means
    changes.append(statistics.mean(after.values())-statistics.mean(before.values()))
    shared=set(before)&set(after)
    common.append(statistics.mean(after[c]-before[c] for c in shared))
    if k==9:print('at nine in both risk sets',len(shared),'earlier winners',sum(before[c]>0 for c in shared))
for name,x in [('primary',changes),('same_systems',common)]:
    d=x[1]-(x[0]+x[2])/2
    published=next(t for t in read(r/'law/results/comparisons.csv') if t['check']==name)
    assert abs(float(published['contrast_pp'])-d)<1e-7
    print(name,d)
