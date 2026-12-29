"""Jules. python3 -B check.py OPRI.zip january.csv.gz PATH_TO_STUDY_04 >check.txt
Audit using archived national aggregates. No network, individual records or fitting.
"""
import csv, gzip, hashlib, io, sys, zipfile
from pathlib import Path
from collections import defaultdict, Counter
from decimal import Decimal as D

if not __debug__: raise RuntimeError("Assertions required")
opr,jan,study=map(Path,sys.argv[1:])
for row in Path(__file__).with_name("INPUTS.sha256").read_text().splitlines():
    sha,name=row.split()
    p={"OPRI.zip":opr,"january.csv.gz":jan}.get(name,study/name)
    h=hashlib.sha256()
    with p.open("rb") as f:
        for block in iter(lambda:f.read(2**20),b""): h.update(block)
    assert h.hexdigest()==sha,name
print("Six input digests verified.")
def table(name):
    with (study/name).open(newline="") as f:
        yield from csv.DictReader(f)
years=range(2000,2020)
cuts=(D(".95"),D(1))
shifts=(-1,0,1)
fields={1:("299905","299932"),2:("999975","999976"),3:("999977","999978")}
def distinct(data,key,value):
    assert key not in data,key
    data[key]=value

birth={}
for r in table("data/births.csv"):
    if r["Births"]: distinct(birth,(r["code"],int(r["year"])),D(r["Births"]))
fertility={}
for r in table("data/enrolment.csv"):
    if r["stage"]=="primary":
        assert r["start"]=="2000" and r["end"]=="2019"
        distinct(fertility,r["code"],D(r["f1"])<D(r["f0"]))
archive={}
for r in table("dates.csv"):
    distinct(archive,(r["code"],int(r["stage"]),D(r["cut"])),(int(r["born"]),int(r["resident"])))
def positive(s):
    if s and D(s)>0: return D(s)
def age(s):
    x=positive(s)
    if x is not None and x==int(x): return int(x)
annual={}
for r in table("data/annual.csv"):
    for stage,(entry,duration) in fields.items():
        distinct(annual,(r["code"],stage,int(r["year"])),
                 (age(r[entry]),age(r[duration]),positive(r["SAP."+str(stage)])))
codes=sorted({c for c,_,_ in annual})
assert set(codes)==set(fertility) and len(codes)==110
def crossing(series,threshold):
    assert len(series)==20
    ref=series[0]*threshold
    return next((year for year in range(2001,2019)
                 if max(series[year-2000:year-1998])<ref),2020)
def band(c,a,d,offset):
    # Offset 1 corresponds to the original calendar ending in t-a.
    spans=[range(y+offset-a-d,y+offset-a) for y in years]
    if any((c,m) not in birth for span in spans for m in span): return None
    return [sum(birth[c,m] for m in span) for span in spans]

old,frames={},{}
for c in codes:
    if not fertility[c]: continue
    for s in fields:
        series=[annual.get((c,s,t),(None,)*3) for t in years]
        if any(None in z for z in series) or len({z[:2] for z in series})!=1: continue
        a,d=series[0][:2]
        born=band(c,a,d,1)
        if born is None: continue
        frames[c,s]=a,d
        for cut in cuts:
            old[c,s,cut]=crossing(born,cut),crossing([z[2] for z in series],cut)
issues=[(k,archive.get(k),old.get(k)) for k in sorted(old.keys()|archive.keys()) if old.get(k)!=archive.get(k)]
print("Original histories",len(frames),"rows",len(old),"differences",issues,flush=True)
if issues: sys.exit("Reconcile archived dates first")

# January values by single age. Compare complete sums without rounding inputs.
pop={}
valid=set(codes)
with gzip.open(jan,"rt",encoding="utf-8-sig",newline="") as f:
    rr=csv.reader(f)
    cols=next(rr)
    ci,ti,vi,agei,spani,ni=[cols.index(k) for k in ("ISO3_code","Time","Variant","AgeGrpStart","AgeGrpSpan","PopTotal")]
    for w in rr:
        if w[ci] not in valid or not "1999"<=w[ti]<="2020" or w[vi]!="Medium" or w[spani]!="1": continue
        if w[ni]:
            distinct(pop,(w[ci],int(w[ti]),int(w[agei])),1000*D(w[ni]))
meta=defaultdict(set)
sap={"SAP."+str(k):k for k in fields}
with zipfile.ZipFile(opr) as z,z.open("OPRI_METADATA.csv") as stream:
    for w in csv.reader(io.TextIOWrapper(stream,encoding="utf-8-sig",newline="")):
        if w[0] in sap and w[1] in valid and "2000"<=w[2]<="2019" and w[3]=="Data Status:Data reporting":
            if "POPULATION DATA:" in w[4]:
                meta[w[1],sap[w[0]],int(w[2])].add(w[4].partition("POPULATION DATA:")[2].strip())
un="UN-DESA World Population Prospects 2024"
labels={un:"UN","National population estimates provided in UIS DEM optional module":"National",
        "Eurostat, Population and Demography Database":"Eurostat"}
def source(k):
    tags=meta.get(k,set())
    return labels.get(next(iter(tags)),"other") if len(tags)==1 else "unknown"
groups=defaultdict(Counter)
passes={}
exact={}
for c in codes:
    for s in fields:
        for t in years:
            k=c,s,t
            stats=groups[s,source(k)]
            a,d,res=annual.get(k,(None,)*3)
            if None in (a,d,res):
                stats["missing UIS"]+=1
                continue
            vals={}
            for j in shifts:
                arr=[pop.get((c,t+j,i)) for i in range(a,a+d)]
                if None not in arr: vals[j]=abs(sum(arr)-res)
            if len(vals)<3:
                stats["incomplete WPP"]+=1
                continue
            passes[k]={j for j in shifts if vals[j]<=d}
            exact[k]={j for j in shifts if vals[j]==0}
            stats["eligible"]+=1
            for typ,seq in [("within",passes[k]),("exact",exact[k])]:
                stats[typ+str(tuple(sorted(seq)))]+=1
print("January offset sets for each year. () means no match, one person per age allowed for within.")
for k in sorted(groups): print(*k,sorted(groups[k].items()))
verified={}
print("Full verified histories by offset and original level-restricted subset")
for s in fields:
    for c in codes:
        keys=[(c,s,t) for t in years]
        if all(k in passes and source(k)=="UN" for k in keys):
            common=set.intersection(*(passes[k] for k in keys))
            if len(common)==1: verified[c,s]=common.pop()
    print(s,sorted(Counter(v for (c,l),v in verified.items() if l==s).items()),
          sorted(Counter(v for (c,l),v in verified.items() if l==s and (c,l) in frames).items()))
if not verified: sys.exit("No common offset verified")
def summary(rows):
    totals=Counter()
    for b,r in rows:
        if b<2020: totals["birth"]+=1
        if r<2020: totals["resident"]+=1
        if max(b,r)<2020:
            totals["both"]+=1
            if abs(b-r)<=2: totals["close"]+=1
        elif b<2020: totals["birth-only"]+=1
        elif r<2020: totals["resident-only"]+=1
        else: totals["neither"]+=1
    return [len(rows)]+[totals[n] for n in ("birth","resident","both","birth-only","resident-only","neither","close")]
def close(b,r):
    return max(b,r)<2020 and abs(b-r)<=2
print("Level cut group calendar N birth resident both birth-only resident-only neither close")
roster=[]
for s in fields:
    frame=[c for c in codes if (c,s) in frames]
    allowed=2*sum(verified.get((c,s))==0 for c in frame)>len(frame)
    for cut in cuts:
        print(s,cut,"all original",*summary([old[c,s,cut] for c in frame]))
        for tag in ["verified"]+(["assume-Jan-t"] if allowed else []):
            before,after=[],[]
            moves=defaultdict(list)
            for c in frame:
                j=0 if tag=="assume-Jan-t" else verified.get((c,s))
                if j is None: continue
                a,d=frames[c,s]
                revised=band(c,a,d,j)
                if revised is None:
                    print("Missing births",tag,c,s,cut)
                    continue
                b,r=old[c,s,cut]
                b2=crossing(revised,cut)
                before.append((b,r))
                after.append((b2,r))
                if close(b,r)!=close(b2,r): moves["gain" if close(b2,r) else "loss"].append(c)
                if (b==2020)!=(b2==2020): moves["censored" if b2==2020 else "newly-seen"].append(c)
                if b2!=b: moves["date-changed"].append(c)
                if c=="JAM": print("Jamaica",s,cut,tag,"original aligned resident",b,b2,r)
                roster.append((s,cut,tag,c,j,2000+j-a-d,b,b2,r))
            print(s,cut,tag,"original",*summary(before))
            print(s,cut,tag,"aligned",*summary(after))
            print("  changes",*(name+"="+str(len(moves[name])) for name in ("date-changed","gain","loss","censored","newly-seen")))
            for name in ("gain","loss","censored","newly-seen"):
                if moves[name]: print("  ",name,*moves[name])
print("All original histories. 2020 means no confirmed crossing. Assumption outside UN verification is sensitivity only.")
print("stage cut system source(s) verified-offset original-birth resident verified-birth assumed-birth")
indexed={(s,t,c,tag):b2 for s,t,tag,c,j,y,b,b2,r in roster}
for (c,s,t),(b,r) in sorted(old.items()):
    labels_here=sorted({source((c,s,y)) for y in years})
    print(s,t,c,",".join(labels_here),verified.get((c,s),"-"),b,r,
          indexed.get((s,t,c,"verified"),"-"),indexed.get((s,t,c,"assume-Jan-t"),"-"))
