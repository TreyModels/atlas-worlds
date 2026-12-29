"""Availability only. No changes in rolls, ratios, coefficients or timing scores."""
from pathlib import Path
import argparse,hashlib,csv,gzip,io
from urllib.request import urlopen
from collections import Counter,defaultdict
from zipfile import ZipFile
from itertools import product


ROOT=Path(__file__).resolve().parent
opurl='https://download.uis.unesco.org/bdds/202602/OPRI.zip'
purl='https://raw.githubusercontent.com/TreyModels/atlas-worlds/3e609ddefc7de3d318f4d0ade20e40c9b410f544/research/MASSMECH/trajectories/data/panel.csv.gz'
ap=argparse.ArgumentParser(description=__doc__)
ap.add_argument('--archive',type=Path)
ap.add_argument('--panel',type=Path)
ap.add_argument('--out',type=Path,default=ROOT/'results')
p=ap.parse_args()
p.out.mkdir(parents=True,exist_ok=True)
def load(path,url,h):
    if path: data=path.read_bytes()
    else:
        with urlopen(url,timeout=120) as f: data=f.read()
    if hashlib.sha256(data).hexdigest()!=h: raise ValueError('Wrong vintage '+url)
    return data
def write(name,fields,rows):
    with (p.out/(name+'.csv')).open('w',newline='') as f:
        w=csv.writer(f,lineterminator='\n')
        w.writerow(fields.split())
        w.writerows(rows)
z=ZipFile(io.BytesIO(load(p.archive,opurl,'7e35482e817d63b0cf638fb695f8a9fd2df9139ae830c0d13f2eba4706d50eca')))
data=load(p.panel,purl,'d86e033ea5b5a36e6328a14777f5a6376f562f03257e76d0997ec6ca7a6e359f')
region={r['code']:r['region'] for r in csv.DictReader(io.StringIO(gzip.decompress(data).decode()))}
exclude=set('ABW ASM BMU CHI CUW CYM FRO GIB GRL GUM HKG IMN MAC MAF MNP NCL PRI PSE PYF SXM TCA VGB VIR XKX'.split())
states=sorted(set(region)-exclude)
assert len(states)==193
codes=['21516','20062','41940','20064','GTVP.2.GPV','GTVP.2.V','299905','299932','999975','999976']
labels=list(csv.reader(io.StringIO(z.read('OPRI_LABEL.csv').decode('utf8'))))
write('labels','indicator title',[(k,v) for k,v in labels[1:] if k in codes or
    ('both sexes' in v and ('Repeaters in' in v or 'Enrolment in Grade' in v or 'Enrolment in grade' in v))])
prefix=tuple(b'"'+v.encode()+b'",' for v in codes)
values={}; sources=defaultdict(set);flags=Counter()
for part in ['DATA_NATIONAL','METADATA']:
    with z.open('OPRI_'+part+'.csv') as f:
        for line in f:
            if not line.startswith(prefix):continue
            row=next(csv.reader([line.decode('utf-8')]))
            i,c,y=row[:3]; y=int(y)
            if not 1998<=y<=2024 or c not in states: continue
            key=i,c,y
            if part=='DATA_NATIONAL':
                v,m,q=row[3:]
                assert key not in values and m in ('','NIL') and (m!='NIL' or float(v)==0)
                values[key]=(float(v),q)
                flags[i,m,q]+=1
            elif row[3]=='Source:Data sources':sources[key].add(row[4].strip())
write('flags','indicator magnitude qualifier reports',[(*k,v) for k,v in sorted(flags.items())])
def get(i,c,y):
    v,q=values.get((i,c,y),(None,None))
    return v if q=='' else None
def src(i,c,y):
    s=sources[i,c,y]
    return next(iter(s)) if len(s)==1 else None

metrics={'primary': ('21516','20062','299905','299932'),
         'lower':('41940','20064','999975','999976')}
annual=defaultdict(set);years=range(1998,2025);origins=range(1999,2023)
stageinfo={}; sourceinfo={}
for c,y in product(states,years):
    for stage,(rep,enrol,entry,duration) in metrics.items():
        nr,n=get(rep,c,y),get(enrol,c,y)
        if nr is None or n is None or n<=0 or not 0<=nr<=n:continue
        annual[stage+'_pair'].add((c,y))
        stageinfo[stage,c,y]=get(entry,c,y),get(duration,c,y)
        sourceinfo[stage,c,y]=src(rep,c,y),src(enrol,c,y)
        if nr>0:annual[stage+'_positive'].add((c,y))
        if stage=='lower' and get('GTVP.2.GPV',c,y)==100:
            annual['general100'].add((c,y))
            v=get('GTVP.2.V',c,y)
            if v==0: annual['voc_zero'].add((c,y))
            if v is None: annual['voc_unknown'].add((c,y))
            if values.get(('GTVP.2.V',c,y),(0,''))[0]>0:
                annual['voc_conflict'].add((c,y))
            else:
                annual['without_conflict'].add((c,y))
windows=defaultdict(set)
for c,t in product(states,origins):
    span=range(t-1,t+3)
    def ok(tag):return all((c,y) in annual[tag] for y in span)
    for stage in metrics:
        if not ok(stage+'_pair'):continue
        windows[stage+'_pair'].add((c,t))
        struct={stageinfo[stage,c,y] for y in span}
        if len(struct)!=1 or not all(next(iter(struct))):continue
        if stage=='lower':
            if ok('general100'): windows['lower_including_conflicts'].add((c,t))
            if not ok('without_conflict'):continue
        labels=['primary'] if stage=='primary' else ['lower_general100']
        if stage=='lower' and ok('voc_zero'): labels.append('lower_explicit_zero')
        source={q for y in span for q in sourceinfo[stage,c,y]}
        same_year=all(a is not None and a==b for a,b in (sourceinfo[stage,c,y] for y in span))
        for label in labels:
            windows[label].add((c,t))
            if ok(stage+'_positive'):windows[label+'_positive'].add((c,t))
            if same_year:windows[label+'_same_source'].add((c,t))
            if same_year and len(source)==1:
                windows[label+'_constant_source'].add((c,t))
                if ok(stage+'_positive'):windows[label+'_positive_constant_source'].add((c,t))
for suffix in ('','_positive','_same_source','_constant_source','_positive_constant_source'):
    for tag in ('general100','explicit_zero'):
        windows['joint_'+tag+suffix]=windows['primary'+suffix]&windows['lower_'+tag+suffix]
for tag in ['primary_pair','lower_pair','primary_positive','lower_positive','general100','voc_zero','voc_unknown','voc_conflict']:
    annual[tag]
write('annual','year '+' '.join(sorted(annual)),[[y]+[sum((c,y) in annual[s] for c in states) for s in sorted(annual)] for y in years])
summary=[];calendar=[];bycountry=[]
for tag,observed in sorted(windows.items()):
    n=Counter(c for c,t in observed)
    eligible={c for c in n if n[c]>=5}
    regions={region[c] for c in eligible}
    summary.append([tag,len(n),len(observed),len(eligible),len(regions),sum(n[c] for c in eligible),int(len(eligible)>=30 and len(regions)>=3)])
    for t in origins:
        v={c for c in states if (c,t) in observed}
        calendar.append([tag,t,len(v),len(v&eligible),len({region[c] for c in v&eligible})])
    for c in sorted(n):
        bycountry.append([tag,c,region[c],n[c],int(c in eligible),' '.join(str(t) for t in origins if (c,t) in observed)])
write('support','sample countries windows countries_ge5 regions_ge5 windows_ge5 clears_size_only',summary)
write('calendar','sample origin countries countries_ge5 regions_ge5',calendar)
write('countries','sample code region windows ge5 origins',bycountry)
print('Coverage only. Samples with pair in name ignore programme and structure checks.')
for x in summary:print(*x)
