"""Independently count published dates with complete eligibility using the saved dates."""
from pathlib import Path
from collections import defaultdict
import csv,gzip,hashlib,sys
root=Path(__file__).resolve().parent
path=Path(sys.argv[1])
assert hashlib.sha256(path.read_bytes()).hexdigest()=='d86e033ea5b5a36e6328a14777f5a6376f562f03257e76d0997ec6ca7a6e359f'
assert hashlib.sha256((root/'dates.csv').read_bytes()).hexdigest()=='5ab2b94fba3aa97e1d00bdd4dd4fa9bcdb66975d10de82be118ce68643a5cedf'
calendar=defaultdict(lambda:defaultdict(list))
with (root/'dates.csv').open() as file:
    for r in csv.DictReader(file):calendar[r['WDI']][r['code']].append(int(r['year']))
schools=defaultdict(set)
with gzip.open(path,'rt') as file:
    for r in csv.DictReader(file):
        if all(not r[k+'_flag'] and float(r[k] or 0)>0 for k in ['staff','roll','age']):
            schools[r['code'],int(r['year'])].add(r['stage'])
summary=(root/'support.txt').read_text()
groups=['primary','lower','upper','tertiary','all']
for code,systems in calendar.items():
    results=summary.split(code+' 2026-12-16')[1].splitlines()[:10]
    print(code,len(systems),sum(map(len,systems.values())))
    for stage in groups:
        matched=[]
        for c,years in systems.items():
            for a,b in zip(years,years[1:]):
                if not (b==a+1 if code=='IQ.SPI.PIL4' else 3<=b-a<=7):continue
                eligible=set.intersection(*(schools[c,t] for t in [a-2,a-1,b+1,b+2]))
                if (set(groups[:-1])<=eligible if stage=='all' else stage in eligible):matched.append((c,a,b))
        key='gap1' if code=='IQ.SPI.PIL4' else 'gap3to7'
        count=(len(matched),len({r[0] for r in matched}))
        assert any(line.startswith(stage+' ') and key+' '+str(count) in line for line in results)
        print(stage,*count)
