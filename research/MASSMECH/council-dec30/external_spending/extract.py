"""Select national aggregates from the first-round CRS extract."""
import csv
from decimal import Decimal
from hashlib import sha256
from pathlib import Path
import sys

p = Path(sys.argv[1])
if sha256(p.read_bytes()).hexdigest() != 'fcf43e90b9ea75ff8a3bc221c7fd7eb2714e91b114881edeaf1b91c544434ba4':
    raise ValueError('Unexpected version. Check the source manifest.')
items = {}
with p.open(encoding='utf-8-sig', newline='') as src:
    for r in csv.DictReader(src):
        if (r['DONOR'],r['SECTOR'],r['MEASURE'],r['FLOW_TYPE']) != ('ALLD','110','100','D'):
            continue
        k = r['code'], int(r['year']), r['MODALITY']
        if not 2010 <= k[1] <= 2025 or k[2] not in ('_T','E01','E02'):
            continue
        assert (r['PRICE_BASE'],r['BASE_PER'],r['UNIT_MEASURE'],r['UNIT_MULT']) == ('Q','2024','USD','6')
        assert k not in items
        value = r['usd_million_2024']
        if value:
            dollars = Decimal(value)*1_000_000
            assert dollars == int(dollars)
            value = int(dollars)
        items[k] = (value, r['OBS_STATUS'])
with open('national.csv','w',newline='') as out:
    writer = csv.writer(out,lineterminator='\n')
    writer.writerow(['code','year','modality','usd_2024','status'])
    for key in sorted(items):
        writer.writerow(key+items[key])
