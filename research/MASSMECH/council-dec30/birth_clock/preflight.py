"""Availability and source inventory only. No comparison of population quantities."""
from pathlib import Path
from hashlib import sha256
from zipfile import ZipFile
from collections import Counter,defaultdict
from decimal import Decimal
import csv,sys,io,gzip
zpath,january,annual=map(Path,sys.argv[1:])
for p,h in ((zpath,'7e35482e817d63b0cf638fb695f8a9fd2df9139ae830c0d13f2eba4706d50eca'),
            (january,'b9a2c95d1608e7ae2c506c1516f1dab60535513c143c49b3e55087515b7ebe91'),
            (annual,'c0f38a3e21ed2c7c83b5b0a681cc9b3c367eafd10234e2b430e72a4b4c6a7aaf')):
    assert sha256(p.read_bytes()).hexdigest()==h
with annual.open() as f:records=list(csv.DictReader(f))
codes={r['code'] for r in records}
ages=set()
with gzip.open(january,'rt',encoding='utf-8-sig',newline='') as f:
    r=csv.reader(f)
    names=next(r)
    assert [names[i] for i in (3,11,12,15,16,19)]==['ISO3_code','Variant','Time','AgeGrpStart','AgeGrpSpan','PopTotal']
    for w in r:
        if w[3] in codes and w[11]=='Medium' and '1999'<=w[12]<='2020' and w[16]=='1' and w[19] and int(w[15])<35:
            key=(w[3],int(w[12]),int(w[15]))
            assert key not in ages
            ages.add(key)
print('National rows',len(records),'systems',len(codes),'systems with single-age returns',len({r[0] for r in ages}))
sources=defaultdict(set)
with ZipFile(zpath) as z,z.open('OPRI_METADATA.csv') as f:
    for w in csv.reader(io.TextIOWrapper(f,encoding='utf-8-sig',newline='')):
        if w[0] in ('SAP.1','SAP.2','SAP.3') and w[1] in codes and '2000'<=w[2]<='2019' and w[3]=='Data Status:Data reporting' and 'POPULATION DATA:' in w[4]:
            sources[w[1],int(w[2]),w[0]].add(w[4])
for k,(entry,length) in enumerate([('299905','299932'),('999975','999976'),('999977','999978')],1):
    sap='SAP.'+str(k)
    complete=[];names=Counter()
    for r in records:
        c,y=r['code'],int(r['year'])
        if not all(r[x] and Decimal(r[x])>0 for x in [entry,length,sap]):continue
        a,d=int(Decimal(r[entry])),int(Decimal(r[length]))
        if not all((c,t,b) in ages for b in range(a,a+d) for t in (y-1,y,y+1)):continue
        complete.append(c)
        tails=[x.partition('POPULATION DATA:')[2].strip() for x in sources[c,y,sap]]
        names[tails[0] if len(tails)==1 and tails[0] else 'no unique population label']+=1
    print(sap,'rows',len(complete),'systems',len(set(complete)))
    for n,count in names.most_common():print(' ',count,n)
