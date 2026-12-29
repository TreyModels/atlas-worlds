"""Map UN codes to study codes from the WPP January population release. Ignore quantities."""
import csv,gzip,sys,hashlib
from pathlib import Path
inp=Path(sys.argv[1])
assert hashlib.sha256(inp.read_bytes()).hexdigest()=='b9a2c95d1608e7ae2c506c1516f1dab60535513c143c49b3e55087515b7ebe91'
codes=set(Path('systems.txt').read_text().split())
mapping={}
with gzip.open(inp,'rt',encoding='utf-8-sig',newline='') as f:
    it=csv.reader(f)
    hdr=next(it)
    assert hdr[3]=='ISO3_code' and hdr[5]=='SDMX_code'
    for r in it:
        if r[3] in codes and r[5].isdigit():
            k=int(r[5])
            assert mapping.setdefault(k,r[3])==r[3]
assert len(set(mapping.values()))==len(mapping)
with open('crosswalk.csv','w',newline='') as f:
    w=csv.writer(f,lineterminator='\n')
    w.writerow(('area','code'))
    w.writerows(sorted(mapping.items()))
print('Mapped',len(mapping),'missing',sorted(codes-set(mapping.values())))
