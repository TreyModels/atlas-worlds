"""Count only availability. No arguments for replay. Use OPRI zip and collector directory for rebuild."""
from collections import defaultdict
from csv import reader, DictReader, writer
from hashlib import sha256
from io import TextIOWrapper
from itertools import combinations
from pathlib import Path
from sys import argv
from zipfile import ZipFile
import json

base = Path(__file__).resolve().parent.parent
target=base/'stage_aid'/'flags.csv'
mapping = {'P':('11220','20062','20162','SAP.1'), 'L':('11260','20064','20164','SAP.2'),
           'U':('11320','20070','20170','SAP.3'), 'T':('11420','25053','25003','SAP.5T8')}
stages = {v[0]:k for k,v in mapping.items()}
available = defaultdict(set)
if len(argv)==1:
    countries={}
    with target.open(newline='') as f:
        records=reader(f)
        keys=next(records)[3:]
        for code,area,year,*cells in records:
            countries[code]=area
            assert len(cells)==len(keys)
            for key,v in zip(keys,cells):
                if v=='1': available[key].add((code,int(year)))
                else: assert v=='0'
    assert len(countries)==217
else:
    # Rebuild the availability table from the collector output and the November OPRI release.
    donor=Path(argv[2])
    uis = Path(argv[1])
    assert sha256(uis.read_bytes()).hexdigest()=='eac7b6f4ae6544974337d65e444330508b44ce94885b74364e59787be659bdac'
    assert sha256((donor/'crs.csv').read_bytes()).hexdigest()=='fcf43e90b9ea75ff8a3bc221c7fd7eb2714e91b114881edeaf1b91c544434ba4'
    assert sha256((donor/'sources/countries.json').read_bytes()).hexdigest()=='c9acf3932785191a649cbc04c3056af4cf64a236e5c3b49d49be25ddb0440bce'
    countries = {x['id']:x['region']['id'] for x in json.loads((donor/'sources/countries.json').read_bytes())[1]
                 if x['region']['id']!='NA'}
    assert len(countries)==217
    if (base/'guarantees/systems.txt').exists():
        assert set(countries)==set((base/'guarantees/systems.txt').read_text().split())
    with (donor/'crs.csv').open(newline='',encoding='utf-8-sig') as f:
        for r in DictReader(f):
            if (r['DONOR'],r['FLOW_TYPE'],r['MEASURE'],r['MODALITY'])!=('ALLD','D','100','_T'): continue
            if r['SECTOR'] not in stages or r['OBS_STATUS']!='A' or not r['usd_million_2024'].strip(): continue
            assert (r['UNIT_MEASURE'],r['UNIT_MULT'],r['PRICE_BASE'],r['BASE_PER'])==('USD','6','Q','2024')
            c,t,k=r['code'],int(r['year']),stages[r['SECTOR']]
            assert c in countries and (c,t) not in available[k]
            available[k].add((c,t))
    wanted = {x for series in mapping.values() for x in series[1:]}
    with ZipFile(uis) as z, z.open('OPRI_DATA_NATIONAL.csv') as f:
        for r in reader(TextIOWrapper(f,encoding='utf-8-sig',newline='')):
            if not r or r[0] not in wanted or r[1] not in countries:continue
            k,c,y,x,m,q=r
            if not x or m or q or not float(x)>0:continue
            available[k].add((c,int(y)))

    keys=sorted(available)
    with target.open('w',newline='') as out:
        w=writer(out,lineterminator='\n')
        w.writerow(['code','region','year',*keys])
        for code,area in sorted(countries.items()):
            for y in range(2000,2027):
                w.writerow([code,area,y,*[int((code,y) in available[k]) for k in keys]])
def intersect(*args):
    return set.intersection(*(available[k] for k in args))
def count(z):
    return '/'.join(map(str,(len(z),len({c for c,t in z}),len({countries[c] for c,t in z}))))
def bracket(pairs, school):
    return {(c,t) for c,t in pairs if all((c,t+d) in school for d in (-2,-1,2,3))}
print('Cells show dates/systems/WB regions. Minimum year refers to first aid year t.')
print('stages start aid_t aid_t_with_students_and_staff aid_t_and_t1 both_outcome_windows also_age')
groups=list(mapping)+[''.join(z) for z in combinations(mapping,2)]+['PLU','PLUT']
recent = []
for g in groups:
    periods = intersect(*g)
    school = intersect(*(x for k in g for x in mapping[k][1:3]))
    ages = intersect(*(mapping[k][3] for k in g))
    for start in [2002,2015,2020,2022]:
        at = {(c,t) for c,t in periods if t>=start}
        pairs = {(c,t) for c,t in at if (c,t+1) in at}
        print(g,start,*[count(z) for z in (at,at&school,pairs,bracket(pairs,school),bracket(pairs,school&ages))])
        if start==2020:
            recent.append((g, bracket(pairs,school),bracket(pairs,school&ages)))
print('Aid starts from 2020 by year t. Cells show dates/systems/WB regions.')
print('stages year both_outcome_windows also_age')
for g,paired,with_age in recent:
    for t in range(2020,2025):
        print(g,t,count({x for x in paired if x[1]==t}),count({x for x in with_age if x[1]==t}))
