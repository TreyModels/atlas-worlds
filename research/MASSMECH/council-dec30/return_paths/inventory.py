"""Check records available for a possible staffing return study. No outcome directions."""
from pathlib import Path
import sys,csv,io
from zipfile import ZipFile
from collections import defaultdict
from decimal import Decimal
from hashlib import sha256
root=Path(__file__).resolve().parent
stages={
 'primary':('20062','20162','SAP.1','299905','299932'),
 'lower':('20064','20164','SAP.2','999975','999976'),
 'upper':('20070','20170','SAP.3','999977','999978'),
 'tertiary':('25053','25003','SAP.5T8')}
def load(path):
    codespath=root.parent/'guarantees/systems.txt'
    assert sha256(codespath.read_bytes()).hexdigest()=='a2c83b20004ecd3910d238247137705d15fa59af5adc072bd2cf4c3fb1f94718'
    codes=set(codespath.read_text().split())
    keys={k for g in stages.values() for k in g}
    age={g[2] for g in stages.values()}
    assert sha256(path.read_bytes()).hexdigest()=='eac7b6f4ae6544974337d65e444330508b44ce94885b74364e59787be659bdac'
    vals={};flags={};sources=defaultdict(set)
    with ZipFile(path) as z:
        def rows(t):
            with z.open('OPRI_'+t+'.csv') as raw:
                for r in csv.reader(io.TextIOWrapper(raw,encoding='utf-8-sig',newline='')):
                    if r and r[0] in keys and r[1] in codes and '2000'<=r[2]<='2025':
                        yield (r[1],r[0],int(r[2])),r[3:]
        for k,(s,m,q) in rows('DATA_NATIONAL'):
            if not s or m or (q and (q!='NAT_EST' or k[1] not in age)):continue
            value=Decimal(s)
            if value>0:
                assert k not in vals
                vals[k]=value
                flags[k]=q
        for k,(kind,text) in rows('METADATA'):
            if kind=='Source:Data sources':sources[k].add(text)
    return sorted(codes),vals,flags,sources

def named(s):
    return s.strip().upper() not in {'','NIL','NA','N/A','UNKNOWN','NOT AVAILABLE','NOT APPLICABLE','-'}
def qualify(data,stage,c,years):
    codes,v,flag,src=data
    p,s,a,*struct=stages[stage]
    for k,label in [(p,'roll'),(s,'staff'),(a,'age')]:
        ids=[(c,k,t) for t in years]
        if not all(key in v for key in ids):return label
        if len({flag[key] for key in ids})!=1:return label+'_flags'
        if any(len(src.get(key,()))!=1 for key in ids):return label+'_source_count'
        names={next(iter(src[key])) for key in ids}
        if len(names)!=1:return label+'_source_change'
        name=next(iter(names))
        if not named(name) or (k==a and not named(name.partition('POPULATION DATA:')[2])):return label+'_unnamed'
    for k in struct:
        x={v.get((c,k,t)) for t in range(min(years),max(years)+1)}
        if len(x)>1 or None in x:return 'structure'
    return 'ok'

if __name__=='__main__':
    data=load(Path(sys.argv[1]))
    print('Coverage only, positive counts and stable reporting at required dates')
    print('Level / offsets / complete periods / systems / systems with disjoint periods')
    for stage in stages:
        for offsets in [(0,3,6),(0,3,6,9),(-3,0,3,6,9),tuple(range(7)),tuple(range(10))]:
            support=defaultdict(list)
            for c in data[0]:
                for t in range(2000-min(offsets),2026-max(offsets)):
                    if qualify(data,stage,c,[t+i for i in offsets])=='ok':support[c].append(t)
            disjoint=sum(max(u)-min(u)>max(offsets)-min(offsets) for u in support.values())
            print(stage,offsets,sum(map(len,support.values())),len(support),disjoint)
