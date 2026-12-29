"""Rebuild published aggregate inputs and inspect availability. No outcome changes computed."""
from collections import Counter, defaultdict
from decimal import Decimal as D
from hashlib import sha256
from pathlib import Path
from zipfile import ZipFile
import csv,io,json,sys

inds={'SCHBSP.%d.WELEC'%i:i for i in [1,2,3]}
ages={1:('299905','299932'),2:('999975','999976'),3:('999977','999978')}
def read_data(path,name,want):
    with ZipFile(path) as z,z.open(name+'.csv') as f:
        for row in csv.reader(io.TextIOWrapper(f,encoding='utf-8-sig',newline='')):
            if row[0] in want and row[1] in codes:
                yield row
if __name__=='__main__':
    wb,sdg,op=map(Path,sys.argv[1:])
    roster=Path('systems.txt')
    for p,h in [(roster,'a2c83b20004ecd3910d238247137705d15fa59af5adc072bd2cf4c3fb1f94718'),
                (wb,'9798a43846f4c11d0a940383e9e588045a28d5e0166d5a13e45f87bf8c0fdeb6'),
                (sdg,'cb74bb6a8d81f4aed1a173732545954a1ddd09008dbd55a4a14a4036723b0fea'),
                (op,'eac7b6f4ae6544974337d65e444330508b44ce94885b74364e59787be659bdac')]:
        assert sha256(p.read_bytes()).hexdigest()==h
    codes=set(roster.read_text().split())
    nat={}
    hd,rows=json.loads(wb.read_bytes(),parse_float=D)
    assert hd['pages']==1 and len(rows)==hd['total']
    print('National update',hd['lastupdated'],'status',Counter(r['obs_status'] for r in rows))
    for r in rows:
        c,y,v=r['countryiso3code'],int(r['date']),r['value']
        assert r['indicator']['id']=='EG.ELC.ACCS.ZS'
        if c in codes and v is not None:
            assert 0<=v<=100 and (c,y) not in nat
            nat[c,y]=v
    print('Population reports',len(nat), min(y for c,y in nat),max(y for c,y in nat))
    source=defaultdict(set)
    for i,c,y,k,v in read_data(sdg,'SDG_METADATA',inds):
        if k=='Source:Data sources' and v.strip():
            source[inds[i],c,int(y)].add(' '.join(v.split()))
    print('Sources',len(source),Counter(len(r) for r in source.values()),Counter(s for r in source.values() for s in r).most_common(6))
    school={}
    for i,c,y,v,m,q in read_data(sdg,'SDG_DATA_NATIONAL',inds):
        key=inds[i],c,int(y)
        assert key not in school
        school[key]=(v,m,q)
    print('School reports',len(school),min(k[2] for k in school),max(k[2] for k in school),Counter((m,q) for v,m,q in school.values()))
    structure={}
    for i,c,y,v,m,q in read_data(op,'OPRI_DATA_NATIONAL',{k for pair in ages.values() for k in pair}):
        if not q and not m and v and D(v)>0:
            assert (i,c,int(y)) not in structure
            structure[i,c,int(y)]=v
    print('Structure',len(structure))
    with open('panel.csv','w',newline='') as f:
        w=csv.writer(f,lineterminator='\n')
        w.writerow('stage code year school magnitude qualifier n_sources source population entry duration'.split())
        for g,c,y in sorted(school):
            s=sorted(source[g,c,y])
            w.writerow([g,c,y,*school[g,c,y],len(s),' | '.join(s),nat.get((c,y),''),
                        *(structure.get((i,c,y),'') for i in ages[g])])
    for g in ages:
        d=Counter()
        for k in school:
            a,c,y=k
            j=(a,c,y+5)
            if g!=a or j not in school or not all((c,t) in nat for t in (y,y+5)):continue
            d['both']+=1
            if not all(school[t][0] and not school[t][1] and school[t][2] in ('','NAT_EST','UIS_EST') for t in (k,j)):continue
            d['valid']+=1
            if len(source[k])!=1 or source[k]!=source[j] or school[k][2]!=school[j][2]:continue
            d['common']+=1
            if not all(structure.get((i,c,y)) and structure[i,c,y]==structure.get((i,c,y+5)) for i in ages[g]):continue
            d['structure']+=1
            d[school[k][2] or 'unflagged']+=1
        print('Five-year pairs',g,d)
