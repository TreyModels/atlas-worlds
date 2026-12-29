"""Coverage only. Run python3 check.py <OPRI.zip> <aid_sources directory>."""
import csv,sys,hashlib,json,zipfile
from pathlib import Path
from collections import defaultdict
from io import TextIOWrapper
uis,aid=map(Path,sys.argv[1:])
crs,frame=aid/'crs.csv',aid/'sources/countries.json'
for fp,h in [(uis,'eac7b6f4ae6544974337d65e444330508b44ce94885b74364e59787be659bdac'),
             (crs,'fcf43e90b9ea75ff8a3bc221c7fd7eb2714e91b114881edeaf1b91c544434ba4'),
             (frame,'c9acf3932785191a649cbc04c3056af4cf64a236e5c3b49d49be25ddb0440bce')]:
    assert hashlib.sha256(fp.read_bytes()).hexdigest()==h
regs={i['id']:i['region']['id'] for i in json.loads(frame.read_text())[1] if i['region']['id']!='NA'}
assert len(regs)==217
# Bits for stages. Never parse the funding field as a number.
keys=['PLUT','11220 11260 11320 11420','20062 20064 20070 25053','20162 20164 20170 25003','SAP.1 SAP.2 SAP.3 SAP.5T8']
bits={k:1<<n for series in keys[1:] for n,k in enumerate(series.split())}
masks=defaultdict(lambda:[0,0,0,0])
with crs.open(encoding='utf-8-sig',newline='') as f:
    for r in csv.DictReader(f):
        if r['SECTOR'] not in keys[1].split() or not r['usd_million_2024'].strip():continue
        if [r[k] for k in 'DONOR FLOW_TYPE MEASURE MODALITY OBS_STATUS'.split()]!=['ALLD','D','100','_T','A']:continue
        assert [r[k] for k in 'PRICE_BASE UNIT_MEASURE UNIT_MULT BASE_PER'.split()]==['Q','USD','6','2024']
        c,t=r['code'],int(r['year'])
        b=bits[r['SECTOR']]
        assert c in regs and not masks[c,t][0]&b
        masks[c,t][0]|=b
where={k:j for j in (2,3,4) for k in keys[j].split()}
with zipfile.ZipFile(uis) as z,z.open('OPRI_DATA_NATIONAL.csv') as f:
    for k,c,t,x,m,q in csv.reader(TextIOWrapper(f,encoding='utf-8-sig')):
        if k in where and c in regs and not m and not q and x and float(x)>0:
            masks[c,int(t)][where[k]-1]|=bits[k]
def report(rows):
    return '%s/%s/%s'%(len(rows),len({c for c,t in rows}),len({regs[c] for c,t in rows}))
print('Dates/systems/regions for two donor years, plus both school intervals, plus ages')
for name in ['P','L','U','T','PL','PU','LU','PLUT']:
    target=sum(1<<keys[0].index(x) for x in name)
    group=[[],[],[]]
    for (c,t),a in masks.items():
        b=a[0]&masks.get((c,t+1),[0])[0]
        if target&b!=target:continue
        group[0].append((c,t))
        age=b
        for y in (t-2,t-1,t+2,t+3):
            _,e,h,s=masks.get((c,y),[0]*4)
            b&=e&h
            age&=s
        if target&b==target:
            group[1].append((c,t))
            if target&age==target:group[2].append((c,t))
    windows=[(2020,2025),(2021,2025)]
    if name=='P':windows+=[(2002,2025),(2002,2019),(2002,2018),(2002,2016),(2017,2019),(2004,2016),(2022,2025),(2002,2015),(2005,2016),(2002,2013),(2002,2017)]
    if name in ['P','PU','PLUT']:windows+=[(y,y) for y in range(2020,2025)]
    if name=='P':
        windows.extend((y,y) for y in range(2002,2020))
        for end in (2016,2019):
            prev={c for c,t in group[2] if 2002<=t<=end}
            after={c for c,t in group[2] if t>=2020}
            print('P age support, systems in both 2002–%d and 2020+:'%end,len(prev&after))
    for lo,hi in windows:
        print(name,lo,hi,*[report([(c,t) for c,t in rows if lo<=t<=hi]) for rows in group])
