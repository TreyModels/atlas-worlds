"""Jules. Independent aggregate audit. python3 -B check.py OPRI.zip >check.txt"""
import csv, hashlib, io, sys, zipfile
from collections import Counter, defaultdict
from decimal import Decimal as D, getcontext
from itertools import product
from pathlib import Path

if not __debug__: raise RuntimeError("Run without -O")
getcontext().prec = 50
here = Path(__file__).resolve().parent
def checked(path, sha):
    if hashlib.sha256(path.read_bytes()).hexdigest() != sha:
        raise ValueError("Input digest differs: "+path.name)
    return path

frame = checked(here.parent/'guarantees/systems.txt','a2c83b20004ecd3910d238247137705d15fa59af5adc072bd2cf4c3fb1f94718')
area = checked(here.parent/'stage_aid/flags.csv','c588b0fbd89e60aacce99864ab27606901d8a98198c7b029002893b9add277e5')
archive = checked(Path(sys.argv[1]),'eac7b6f4ae6544974337d65e444330508b44ce94885b74364e59787be659bdac')
systems = set(frame.read_text().split())
regions = {}
with area.open() as f:
    for row in csv.DictReader(f):
        assert row["region"] and row["region"] == regions.setdefault(row["code"],row["region"])
assert len(systems)==217 and systems <= regions.keys()
print("Archive and both frame digests matched. Systems",len(systems))
G,V,T,H,P = "GTVP.3.GPV","GTVP.3.V","20070","20170","SAP.3"
structure = tuple(map(str,range(999975,999979)))
wanted = {G,V,T,H,P,*structure}
values, sources = {}, defaultdict(set)
with zipfile.ZipFile(archive) as z:
    for table in ("DATA_NATIONAL","METADATA"):
        with z.open("OPRI_"+table+".csv") as stream:
            for r in csv.reader(io.TextIOWrapper(stream, encoding="utf-8-sig",newline="")):
                if not r or r[0] not in wanted or r[1] not in systems or not "2015"<=r[2]<="2024":
                    continue
                k = (r[1],int(r[2]),r[0])
                if table=="DATA_NATIONAL":
                    assert k not in values
                    values[k] = tuple(r[3:])
                elif r[3]=="Source:Data sources":
                    sources[k].add(r[4])

bad = {"","NIL","NA","N/A","UNKNOWN","NOT AVAILABLE","NOT APPLICABLE","-"}
def source(k):
    s = sources.get(k,set())
    if len(s)!=1: return None
    text = next(iter(s))
    if text.strip().upper() in bad: return None
    if k[-1]==P:
        text = text.partition('POPULATION DATA:')[2]
        if text.strip().upper() in bad: return None
    return text

def valid(k):
    number,mag,flag = values.get(k,("","",""))
    if not number or mag or flag and (k[-1]!=P or flag!="NAT_EST"): return False
    return 0<=D(number)<=100 if k[-1] in (G,V) else D(number)>0

def x(c,y,k):
    return D(values[c,y,k][0])

def stable(keys):
    labels = {source(k) for k in keys}
    return len(labels)==1 and None not in labels

def stage(c,years):
    keys = list(product([c],years,[G,V,T]))
    if not all(map(valid,keys)): return "data"
    if any(abs(x(c,y,G)+x(c,y,V)-100)>D(".00002") for y in years): return "sum"
    if not stable(keys): return "source"
    return "ok"

def support(c,ends,k):
    keys = [(c,y,k) for y in ends]
    return (all(map(valid,keys)) and stable(keys) and
            len({values[key][2] for key in keys})==1)

years = (2015,2018,2021)
eligible,fail = {},Counter()
for c,t in product(sorted(systems),years):
    ends = (t,t+3)
    span = range(t,t+4)
    reason = stage(c,ends)
    if reason=="ok":
        for k in structure:
            if (not all(valid((c,y,k)) for y in span) or len({x(c,y,k) for y in span})>1):
                reason = k
                break
    fail[reason]+=1
    if reason=="ok":
        eligible[c,t]=(stage(c,span)=="ok",support(c,ends,H),support(c,ends,P))

def size(keys):
    cs = {c for c,t in keys}
    return len(keys),len(cs),len({regions[c] for c in cs})

print("First failed check in data, sum, source, structure order",sorted(fail.items()))
print("Annual, teachers, population masks",sorted(Counter(eligible.values()).items()))
print("Periods, systems, regions",size(eligible))
for variable in (H,P):
    why = Counter()
    for c,t in eligible:
        keys = [(c,t,variable),(c,t+3,variable)]
        why["data" if not all(map(valid,keys)) else "source" if not stable(keys)
            else "flag" if values[keys[0]][2] != values[keys[1]][2] else "ok"] += 1
    print("Support",variable,sorted(why.items()))
age_prefix_changes = sum(sources[c,t,P]!=sources[c,t+3,P] for (c,t),(_,_,p) in eligible.items() if p)
print("Age passes with changed prefix",age_prefix_changes)
print("Endpoint share and total status across all dates (empty=missing value, clear=number with no flag)")
for k in (G,V,T):
    stats = Counter()
    for c,y in product(systems,(*years,2024)):
        num,m,q = values.get((c,y,k),("","",""))
        stats[(m or q) if m or q else "clear" if num else "empty"] += 1
    print(k,sorted(stats.items()))
if size(eligible)[1]<30 or size(eligible)[2]<3:
    sys.exit("Gate failed")

def level(c,y,k,side):
    total = x(c,y,T) + side*D(".5")
    if k==T: return total
    if k==H: return x(c,y,H)
    share = max(0,min(100,x(c,y,k)+side*D(".005")))
    return total*share/100

def change(c,t,k,side):
    if k==P: # Sign of pupil-to-population ratio change via positive cross-products
        return level(c,t+3,T,side)*x(c,t,P)-level(c,t,T,-side)*x(c,t+3,P)
    return level(c,t+3,k,side)-level(c,t,k,-side)

def direction(c,t,k,pad=1):
    if change(c,t,k,-pad)>0: return "+"
    if change(c,t,k,pad)<0: return "-"
    return "?"

def residual(c,y):
    return level(c,y,T,0) - level(c,y,G,0) - level(c,y,V,0)
diffs = [residual(c,t+3)-residual(c,t) for c,t in eligible]
print("Nonzero total change minus route changes, minimum and maximum",sum(d!=0 for d in diffs),min(diffs),max(diffs))
signs = {key:tuple(direction(*key,k) for k in (G,V,T)) for key in eligible}
printed = {key:tuple(direction(*key,k,0) for k in (G,V,T)) for key in eligible}
large = {key:tuple(change(*key,k,-1)>D(".02")*level(*key,T,1) for k in (G,V)) for key in eligible}
balanced = {c for c in systems if all((c,t) in eligible for t in years)}
common = [key for key,(_,h,p) in eligible.items() if h and p]
print("Signs G V total. '?' includes ties. Each block begins with periods, systems, regions.")
print("Conditional rows show growing route, periods, systems, both growing, total + - ?")
def report(label,keys,sign=signs,big=False,details=False):
    print(label,*size(keys))
    if details: print("Observed triples",sorted(Counter("".join(sign[k]) for k in keys).items()))
    for i,letter in enumerate("GV"):
        chosen = [k for k in keys if (large[k][i] if big else sign[k][i]=="+")]
        print(" ",letter,*size(chosen)[:2],sum(sign[k][1-i]=="+" for k in chosen),
              *(sum(sign[k][2]==s for k in chosen) for s in "+-?"))
report("full",eligible,details=True)
report("printed",eligible,printed)
report("balanced",[k for k in eligible if k[0] in balanced])
report("annual",[k for k in eligible if eligible[k][0]])
report("staff",[k for k in eligible if eligible[k][1]])
report("age",[k for k in eligible if eligible[k][2]])
report("common",common,details=True)
report("larger",eligible,big=True)
report("larger common",common,big=True)
for t in years: report(t,[k for k in eligible if k[1]==t])
for reg in sorted(set(regions.values())):
    report(reg,[k for k in eligible if regions[k[0]]==reg])
print("Transitions including unresolved signs, last column gives strict reversals.")
for i,letter in enumerate("GV"):
    for t in years[:2]:
        pairs = Counter(signs[c,t][i]+signs[c,t+3][i] for c in systems
                        if (c,t) in eligible and (c,t+3) in eligible)
        print(letter,t,sum(pairs.values()),sorted(pairs.items()),pairs["+-"]+pairs["-+"])
print("Common subset: total pupils, teachers, pupils per age resident")
print(sorted(Counter(signs[k][2]+direction(*k,H)+direction(*k,P) for k in common).items()))

print("Equal system weight among systems with growth. Mean and omit-one extremes.")
for i,letter in enumerate("GV"):
    bycode = defaultdict(list)
    for (c,t),row in signs.items():
        if row[i]=="+": bycode[c].append(row)
    for field,index,desired in [("both",1-i,"+"),("total+",2,"+"),("total-",2,"-"),("total?",2,"?")]:
        rates = [D(sum(r[index]==desired for r in rows))/len(rows) for rows in bycode.values()]
        if len(rates)>1:
            avg = sum(rates)/len(rates)
            print(letter,field,*(f"{v:.9f}" for v in [avg,(sum(rates)-max(rates))/(len(rates)-1),
                  (sum(rates)-min(rates))/(len(rates)-1)]))
print("Audit keys. Codes grouped by G,V,total and annual,staff,age (1 present, 0 absent).")
for t in years:
    roster = defaultdict(list)
    for key,(a,h,p) in eligible.items():
        if key[1]==t:
            roster["".join(signs[key])+" "+"".join(str(int(v)) for v in (a,h,p))].append(key[0])
    for tag,codes in sorted(roster.items()): print(t,tag," ".join(codes))
