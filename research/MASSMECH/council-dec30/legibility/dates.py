"""Retain only dates and availability, never the indicator value. Inputs are national WDI API extracts."""
import csv,sys,json,hashlib,urllib.request
from pathlib import Path
root=Path(__file__).resolve().parent
series=['SP.REG.BRTH.ZS','SP.REG.DTHS.ZS','IQ.SPI.PIL4']
codes=set((root.parent/'guarantees/systems.txt').read_text().split())
assert len(codes)==217
archive=[]
for k in series:
    url=f'https://api.worldbank.org/v2/country/all/indicator/{k}?format=json&per_page=25000&source=2'
    src=(Path(sys.argv[1])/f'mm30-leg-{k}.json').read_bytes() if len(sys.argv)>1 else urllib.request.urlopen(url,timeout=60).read()
    h=hashlib.sha256(src).hexdigest()
    meta,rows=json.loads(src)
    assert meta['pages']==1 and len(rows)==meta['total']
    signature=f"{k} {meta['lastupdated']} {h}"
    if signature not in (root/'support.txt').read_text().splitlines():
        raise ValueError('Source differs from the version used for this inventory. Use the archived dates.')
    for r in rows:
        if r['countryiso3code'] in codes and r['value'] is not None:
            assert r['indicator']['id']==k and r['obs_status']==''
            archive.append((k,r['countryiso3code'],int(r['date'])))
assert len(archive)==len(set(archive))
with (root/'dates.csv').open('w',newline='') as f:
    out=csv.writer(f,lineterminator='\n')
    out.writerow(['WDI','code','year'])
    out.writerows(sorted(archive))
