"""Pass paths to trajectories/data/panel.csv.gz and optional local WB API JSON directory. Coverage only."""
import sys,csv,json,gzip,hashlib,urllib.request
from pathlib import Path
from collections import defaultdict,Counter
with gzip.open(sys.argv[1],'rt') as f:
    school=defaultdict(set)
    countries=set()
    for r in csv.DictReader(f):
        c,t=r['code'],int(r['year'])
        countries.add(c)
        if all(r[k] and float(r[k])>0 and not r[k+'_flag'] for k in ('age','roll','staff')):
            school[r['stage']].add((c,t))
assert len(countries)==217
print('frame',hashlib.sha256(Path(sys.argv[1]).read_bytes()).hexdigest())
for k in ('SP.REG.BRTH.ZS','SP.REG.DTHS.ZS','IQ.SPI.PIL4'):
    url=f'https://api.worldbank.org/v2/country/all/indicator/{k}?format=json&per_page=25000&source=2'
    raw=(Path(sys.argv[2])/f'mm30-leg-{k}.json').read_bytes() if len(sys.argv)>2 else urllib.request.urlopen(url,timeout=60).read()
    meta,obs=json.loads(raw)
    assert meta['pages']==1 and len(obs)==meta['total']
    print(k,meta['lastupdated'],hashlib.sha256(raw).hexdigest())
    data=defaultdict(list)
    for r in obs:
        c=r['countryiso3code']
        if c in countries and r['value'] is not None:data[c].append(int(r['date']))
    for years in data.values():
        years.sort()
        assert len(years)==len(set(years))
    years=sum(data.values(),[])
    print('first last records systems 2+ 3+ 5+',min(years),max(years),len(years),*[sum(len(s)>=n for s in data.values()) for n in (1,2,3,5)])
    print("dates", sorted(Counter(years).items()))
    print("status", Counter(r['obs_status'] for r in obs if r['countryiso3code'] in countries and r['value'] is not None))
    def support(z):return (len(z),len(set(x[0] for x in z)))
    pairs=[(c,a,b) for c,y in data.items() for a,b in zip(y,y[1:])]
    print('adjacent calendar-year pairs',support([p for p in pairs if p[2]-p[1]==1]))
    for group in ('primary','lower','upper','tertiary','all'):
        s=school[group] if group!='all' else set.intersection(*school.values())
        both=[(c,a,b) for c,a,b in pairs if all((c,t) in s for t in (a-2,a-1,b+1,b+2))]
        eligible=[p for p in both if 3<=p[2]-p[1]<=7]
        print(group,'consecutive reports',support(both),'gap3to7',support(eligible),'3to7 all school years pre2020',support([p for p in eligible if p[2]<=2017]),'gap1',support([p for p in both if p[2]-p[1]==1]))
