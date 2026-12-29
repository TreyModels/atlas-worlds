"""Coverage only. Do any series occur together within one UIS release?"""
from zipfile import ZipFile
from pathlib import Path
from collections import defaultdict, Counter
from hashlib import sha256
import csv,gzip,sys,io
zfile,trajectory=map(Path,sys.argv[1:])
assert sha256(zfile.read_bytes()).hexdigest()=='cb74bb6a8d81f4aed1a173732545954a1ddd09008dbd55a4a14a4036723b0fea'
assert sha256(trajectory.read_bytes()).hexdigest()=='d86e033ea5b5a36e6328a14777f5a6376f562f03257e76d0997ec6ca7a6e359f'
with gzip.open(trajectory,'rt') as f: frame={row['code']:row['region'] for row in csv.DictReader(f)}
series=['PTRHC','QUTPIS6','TRTP']
levels=['1','2','3','5T8']
ids={v+'.'+l for v in series for l in levels}
with ZipFile(zfile) as z:
    labels={row['INDICATOR_ID']:row['INDICATOR_LABEL_EN'] for row in csv.DictReader(io.TextIOWrapper(z.open('SDG_LABEL.csv'),encoding='utf-8-sig')) if row['INDICATOR_ID'] in ids}
    print('labels absent',sorted(ids-set(labels)))
    metadata=Counter()
    obs=defaultdict(set)
    for file in ['SDG_DATA_NATIONAL.csv','SDG_METADATA.csv']:
        with z.open(file) as src:
            reader=csv.reader(io.TextIOWrapper(src,encoding='utf-8-sig',newline=''),strict=True)
            hdr=next(reader)
            for cells in reader:
                if not cells or cells[0] not in ids: continue
                row=dict(zip(hdr,cells))
                k=row['INDICATOR_ID'];c=row['COUNTRY_ID']
                if k not in ids or c not in frame:continue
                v,l=k.split('.')
                if 'TYPE' in row:
                    metadata[v,row['TYPE']]+=1
                    continue
                if row['MAGNITUDE'].strip() or row['QUALIFIER'].strip() or not row['VALUE']:continue
                if not 0<float(row['VALUE']) or (v!='PTRHC' and float(row['VALUE'])>100):continue
                obs[l,c,int(row['YEAR'])].add(v)
    print('records by metadata type',metadata)
    for level in levels:
        for need in [set(series[:2]),set(series[::2]),set(series)]:
            dates=Counter()
            for c in frame:
                for t in range(2000,2023):
                    if all(need<=obs[level,c,t+j] for j in (0,3)):
                        dates[c]+=1
            print(level,','.join(sorted(need)),len(dates),len({frame[c] for c in dates}),sum(dates.values()),sum(n>=5 for n in dates.values()))
