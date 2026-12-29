"""No growth calculations. Audit compatibility and endpoint availability only."""
from pathlib import Path
from zipfile import ZipFile
import csv,hashlib,io,gzip,sys
from collections import defaultdict,Counter
root=Path(__file__).resolve().parent
archive,panel=map(Path,sys.argv[1:])
assert hashlib.sha256(archive.read_bytes()).hexdigest()=='7e35482e817d63b0cf638fb695f8a9fd2df9139ae830c0d13f2eba4706d50eca'
assert hashlib.sha256(panel.read_bytes()).hexdigest()=='d86e033ea5b5a36e6328a14777f5a6376f562f03257e76d0997ec6ca7a6e359f'
with gzip.open(panel,'rt') as f:
 region={v['code']:v['region'] for v in csv.DictReader(f) if v['stage']=='tertiary'}
series=['25053','26637','SAP.5T8','25003','OE.5T8.40510']
rows=defaultdict(dict)
meta=Counter()
for table in ['DATA_NATIONAL','METADATA']:
 with ZipFile(archive) as z, z.open('OPRI_'+table+'.csv') as f:
    hdr=next(csv.reader([f.readline().decode('utf-8-sig')]))
    for line in f:
        if not line.startswith(tuple(('"'+x+'",').encode() for x in series)):continue
        v=dict(zip(hdr,next(csv.reader([line.decode('utf-8')]))))
        code,year,id_=v['COUNTRY_ID'],int(v['YEAR']),v['INDICATOR_ID']
        if code not in region or year<2013 or year>2024:continue
        if table=='METADATA':
            meta[id_,v['TYPE']]+=1
            continue
        m=v['MAGNITUDE'].strip()
        value=float(v['VALUE']) if v['VALUE'] else None
        if not v['QUALIFIER'].strip() and (not m or (m=='NIL' and value==0)) and value is not None:
            assert id_ not in rows[code,year]
            rows[code,year][id_]=value
def ok(c,y):
    v=rows[c,y]
    return v.get('25053',0)>0 and 0<=v.get('26637',-1)<=v['25053']
print('Unflagged joint reports. Metadata rows',meta)
for start in (2013,2015,2018):
 for criteria in ('ends','four','plus_age','plus_staff'):
    support=Counter()
    for c in region:
        for t in range(start,2022):
            dates=list(range(t,t+4))
            if not all(ok(c,y) for y in ([t,t+3] if criteria=='ends' else dates)):continue
            if criteria in ('plus_age','plus_staff') and not all(rows[c,y].get('SAP.5T8',0)>0 for y in [t,t+3]):continue
            if criteria=='plus_staff' and not all(rows[c,y].get('25003',0)>0 for y in [t,t+3]):continue
            support[c]+=1
    print(start,criteria,len(support),sum(support.values()),len({region[c] for c in support}),sum(n>=5 for n in support.values()))
