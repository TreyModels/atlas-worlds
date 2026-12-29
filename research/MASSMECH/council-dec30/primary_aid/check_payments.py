"""Use the public donor aggregate files and their hash manifest to check the two payments."""
import csv, sys, hashlib
from pathlib import Path
from decimal import Decimal
root=Path(__file__).resolve().parent
src=Path(sys.argv[1])
lookup={r['file']:r['sha256'] for r in csv.DictReader((src/'sources.csv').open(newline=''))}
raw={}
for start in [2002,2006,2010,2014]:
    name=f'all_{start}.csv'
    path=src/'sources'/name
    assert hashlib.sha256(path.read_bytes()).hexdigest()==lookup[name]
    with path.open(encoding='utf-8-sig',newline='') as f:
        rows=csv.reader(f)
        keys=next(rows)
        for row in rows:
            if row[8]!='11220' or row[10]!='100' or row[16]!='D':continue
            r=dict(zip(keys,row))
            if r['OBS_STATUS']!='A' or not r['OBS_VALUE']:continue
            assert tuple(r[k] for k in ['DONOR','SECTOR','MEASURE','FLOW_TYPE','MODALITY','CHANNEL','MD_DIM',
                'UNIT_MEASURE','BASE_PER','PRICE_BASE','UNIT_MULT'])==('ALLD','11220','100','D','_T','_T','_T','USD','2024','Q','6')
            key=r['RECIPIENT'],int(r['TIME_PERIOD'])
            assert key not in raw
            raw[key]=Decimal(r['OBS_VALUE'])
used=set()
with (root/'national.csv').open(newline='') as f:
    rows=list(csv.DictReader(f))
for r in rows:
    for j in [0,1]:
        key=(r['code'],int(r['t'])+j)
        assert Decimal(r['aid'+str(j)])==raw[key]
        used.add(key)
print(len(used),'distinct annual amounts in',len(rows),'pairs verified against the four OECD files.')
