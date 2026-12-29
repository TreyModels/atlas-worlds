"""Jules, 30 December 2026. Run with path to aid_sources. Public aggregates only."""
from collections import Counter,defaultdict
from pathlib import Path
from decimal import Decimal
from hashlib import sha256
from statistics import mean
import sys,csv,json
root=Path(sys.argv[1])
src=root/'sources'
def checksum(p):return sha256(p.read_bytes()).hexdigest()
manifest={r['file']:r['sha256'] for r in csv.DictReader((root/'sources.csv').open())}
assert checksum(root/'crs.csv')=='fcf43e90b9ea75ff8a3bc221c7fd7eb2714e91b114881edeaf1b91c544434ba4'
assert checksum(src/'countries.json')==manifest['countries.json']
countries=sorted(x['id'] for x in json.loads((src/'countries.json').read_bytes())[1] if x['region']['id']!='NA')
assert len(set(countries))==len(countries)==217
raw,extract={},{}
digits=Counter()
def parse(p,israw):
    dest=raw if israw else extract
    with p.open(encoding='utf-8-sig',newline='') as f:
        it=csv.reader(f); keys=next(it)
        for row in it:
            if israw and (row[4],row[8],row[10],row[16])!=('ALLD','110','100','D'):continue
            d=dict(zip(keys,row))
            if (d['DONOR'],d['SECTOR'],d['MEASURE'],d['FLOW_TYPE'])!=('ALLD','110','100','D'):continue
            c=d['RECIPIENT' if israw else 'code']
            y=int(d['TIME_PERIOD' if israw else 'year']); m=d['MODALITY']
            if c not in countries or not 2010<=y<=2025 or m not in ('_T','E01','E02'):continue
            if israw:
                assert (d['CHANNEL'],d['MD_DIM'],d['MD_ID'])==('_T','_T','0')
                digits[d['DECIMALS']]+=1
            assert (d['PRICE_BASE'],d['UNIT_MEASURE'],d['UNIT_MULT'],d['BASE_PER'])==('Q','USD','6','2024')
            a=d['OBS_VALUE' if israw else 'usd_million_2024']
            if a:
                a=Decimal(a)*1000000
                assert int(a)==a
                a=int(a)
            else:a=None
            key=(c,y,m)
            assert key not in dest,key
            dest[key]=(a,d['OBS_STATUS'],p.name if israw else d['source'])
for p in sorted([*src.glob('all_*.csv'),*src.glob('modality_*.csv')]):
    assert checksum(p)==manifest[p.name]
    parse(p,True)
parse(root/'crs.csv',False)
assert raw==extract, (len(raw),len(extract),list(set(raw.items())^set(extract.items()))[:2])
print('exact aggregate rows',len(raw),'DECIMALS',digits,'status',Counter(v[1] for v in raw.values()))
tot={}; e={}; exclusions=Counter()
for c in countries:
    for y in range(2010,2026):
        values=[raw.get((c,y,m),(None,None,None)) for m in ('_T','E01','E02')]
        t,a,b=(z[0] if z[1]=='A' else None for z in values)
        if t is None or t<=0:exclusions['missing/invalid T']+=1;continue
        tot[c,y]=t
        if a is None or b is None:exclusions['missing/invalid E']+=1;continue
        if min(a,b)<0 or a+b>t:exclusions['invalid sum or sign']+=1;continue
        e[c,y]=a,b
print('totals',len(tot),'components',len(e),exclusions)
def sign(v,tol):
    return '+' if v>tol else '-' if v < -tol else '0' if v==0 else '~'
def check(starts,lag=3,sub=False,which=(0,1)):
    known=defaultdict(list); allpairs=Counter(); rev=defaultdict(list)
    for c in countries:
        for y in starts:
            i,j=(c,y),(c,y+lag)
            if i not in tot or j not in tot:continue
            delta=tot[j]-tot[i]
            cutoff=max(2000000,tot[i])
            if sub and abs(delta)*20<cutoff:continue
            s=sign(delta,1)
            allpairs[s]+=1
            if i not in e or j not in e:continue
            adj=delta-sum(e[j][k]-e[i][k] for k in which)
            b=sign(adj,1+len(which))
            if sub and abs(adj)*20<cutoff:b='small'
            known[s,b].append(i)
            if s+b in ('+-','-+'):rev[s].append(i)
    print('tested',sum(map(len,known.values())),'systems',len({c for cells in known.values() for c,y in cells}),'ever',len({c for cells in rev.values() for c,y in cells}),'matrix',{k:len(v) for k,v in known.items()})
    for s in ('+','-'):
        cnt=Counter(c for k,v in known.items() if k[0]==s for c,y in v)
        hits=Counter(c for c,y in rev[s])
        print(s, 'reversals, known, all, reversed systems, known systems, eq mean, first:',len(rev[s]),sum(cnt.values()),allpairs[s],len(hits),len(cnt),mean(hits[c]/cnt[c] for c in cnt),rev[s][:1])
base=range(2010,2023)
print('primary');check(base)
print('substantial');check(base,sub=True)
for label,y,lag,k in [('disjoint',range(2010,2023,4),3,(0,1)),('pre',range(2010,2017),3,(0,1)),('late',range(2020,2023),3,(0,1)),('annual',range(2010,2025),1,(0,1)),('E01',base,3,(0,)),('E02',base,3,(1,))]:
    print(label); check(y,lag,False,k)
