"""Eligibility and discordant age/pupil movements, UIS OPRI. No staff directions here."""
from pathlib import Path
from decimal import Decimal, getcontext
from hashlib import sha256
from zipfile import ZipFile
from collections import defaultdict, Counter
import csv, io, sys

getcontext().prec = 64
root = Path(__file__).resolve().parent
base = root.parent
teachers = ('20164','20170')
pupils = ('20064','20070')
ages = ('SAP.2','SAP.3')
structure = ('999975','999976','999977','999978')
offsets = {**{k:(-4,-1,0,3,4,7) for k in teachers},
           **{k:(0,3) for k in pupils+ages},
           **{k:tuple(range(-4,8)) for k in structure}}
def verify(path,digest):
    assert sha256(path.read_bytes()).hexdigest() == digest, path
    return path
def save(path, rows):
    with (root/path).open('w',newline='') as f:
        out = csv.DictWriter(f,fieldnames=list(rows[0]),lineterminator='\n')
        out.writeheader()
        out.writerows(rows)
def direction(a,b):
    return (a>b)-(a<b)
def shift(lo,hi,later_lo,later_hi):
    return direction(later_hi*lo,later_lo*hi)
def gate(rows):
    return (len({r['code'] for r in rows}) >= 30 and
            len({r['region'] for r in rows if r['region']}) >= 3)
def named(s):
    return s.strip().upper() not in {'','NIL','NA','N/A','UNKNOWN','NOT AVAILABLE','NOT APPLICABLE','-'}
def read(z,filename,codes):
    with z.open('OPRI_'+filename+'.csv') as file:
        for row in csv.reader(io.TextIOWrapper(file,encoding='utf-8-sig',newline='')):
            if row and row[0] in offsets and row[1] in codes and '2000'<=row[2]<='2025':
                yield (row[1],row[0],int(row[2])), row[3:]
def run(path):
    verify(root/'PLAN.md','536f0532ad2d3e0c1736bf0ae21b543d019182220de2995172d3a7f30155fba1')
    frame = verify(base/'guarantees/systems.txt','a2c83b20004ecd3910d238247137705d15fa59af5adc072bd2cf4c3fb1f94718')
    codes = sorted(set(frame.read_text().split()))
    assert len(codes)==217
    regions = {}
    with verify(base/'stage_aid/flags.csv','c588b0fbd89e60aacce99864ab27606901d8a98198c7b029002893b9add277e5').open() as f:
        for row in csv.DictReader(f):
            assert row['region'] and regions.setdefault(row['code'],row['region'])==row['region']
    v, sources, status = {},defaultdict(set),{}
    with ZipFile(verify(path,'eac7b6f4ae6544974337d65e444330508b44ce94885b74364e59787be659bdac')) as z:
        for key,(s,m,q) in read(z,'DATA_NATIONAL',codes):
            if not s or m or (q and (key[1] not in ages or q!='NAT_EST')): continue
            x=Decimal(s)
            if x>0:
                assert key not in v
                v[key],status[key] = x,q
        for key,(kind,s) in read(z,'METADATA',codes):
            if kind=='Source:Data sources': sources[key].add(s)
    inventory, eligible, audit = [],[],[]
    marker = 'POPULATION DATA:'
    for c in codes:
        for t in range(2004,2019):
            info=dict(code=c,region=regions[c],t=t)
            row=dict(**info,reason='',age_flag='',source='',pupil_sign='',age_sign='',comparison='')
            inventory.append(row)
            def keys(k): return [(c,k,t+i) for i in offsets[k]]
            def screen():
                for label,group in [('staff',teachers),('pupils',pupils),('ages',ages)]:
                    if not all(key in v for k in group for key in keys(k)):return label
                flags = {status[key] for k in ages for key in keys(k)}
                if len(flags)!=1: return 'age_status_change'
                meta={}
                for k in teachers+pupils+ages:
                    cells = [sources[key] for key in keys(k)]
                    if any(len(s)!=1 for s in cells) or any(s!=cells[0] for s in cells):
                        return 'source_'+k
                    s=next(iter(cells[0]))
                    if not named(s):return 'source_'+k
                    meta[k]=s
                name = {meta[k].partition(marker)[2] for k in ages}
                if len(name)!=1 or not named(next(iter(name))):return 'age_source'
                for k in structure:
                    levels={v.get(key) for key in keys(k)}
                    if len(levels)!=1 or None in levels:return 'structure_'+k
                row.update(age_flag=next(iter(flags)) or 'unflagged',source=next(iter(name)).strip())
                def change(pair):
                    return shift(*(v[c,k,y] for y in [t,t+3] for k in pair))
                p,d=change(pupils),change(ages)
                row.update(pupil_sign=p,age_sign=d,comparison={0:'tie',1:'same',-1:'opposite'}[p*d])
                eligible.append({**info,**{k:meta[k] for k in teachers+pupils+ages},
                                 **{k:v[c,k,t] for k in structure}})
                if p*d<0:audit.append(row)
                return 'complete'
            row['reason']=screen()
    save('support.csv',inventory)
    save('sources.csv',eligible)
    complete=[r for r in inventory if r['reason']=='complete']
    strict=[r for r in complete if r['age_flag']=='unflagged']
    print('Rule, histories, systems')
    for field,rows in [('frame',inventory),('complete',complete),('unflagged',strict),
                       ('opposite',audit)]:
        print(field,len(rows),len({r['code'] for r in rows}))
    print(Counter(r['reason'] for r in inventory))
    print(Counter(r['comparison'] for r in complete))
    for k in ('region','source','pupil_sign'):
        for label in sorted({r[k] for r in complete}):
            def size(rows):
                ids=[r['code'] for r in rows if r[k]==label]
                return len(ids),len(set(ids))
            print(k,label,'complete',size(complete),'opposite',size(audit))
    print('Pass',gate(audit))
    if gate(audit):
        records=[]
        for r in audit:
            c,t=r['code'],r['t']
            records.append({**r,**{f'{k}_{i}':v[c,k,t+i] for k in teachers+pupils+ages for i in offsets[k]}})
        save('opposing.csv',records)
if __name__=='__main__':run(Path(sys.argv[1]))
