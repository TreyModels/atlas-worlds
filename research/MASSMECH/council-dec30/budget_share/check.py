"""Jules. Rebuild and audit from the prior annual aggregate extract.
Run python3 -B check.py >check.txt. All arithmetic except resampling uses Decimal.
"""
import csv, hashlib, os
from collections import Counter, defaultdict
from decimal import Decimal as D, getcontext
from pathlib import Path

for var in ("OPENBLAS_NUM_THREADS","VECLIB_MAXIMUM_THREADS","MKL_NUM_THREADS",
            "OMP_NUM_THREADS","NUMEXPR_NUM_THREADS"):
    os.environ[var]="1"
import numpy as np

if not __debug__: raise RuntimeError("Run with assertions enabled")
getcontext().prec=56
base=Path(__file__).resolve().parent.parent/"growth"
def read(name,sha):
    file=base/name
    assert hashlib.sha256(file.read_bytes()).hexdigest()==sha
    with file.open(newline="") as f:
        yield from csv.DictReader(f)

def sign(amount,start):
    if abs(amount)<start/D(10**6): return "0"
    return "+" if amount>0 else "-"

def size(keys):
    return f"{len(keys)}/{len({k[0] for k in keys})}"

annual={}
for r in read("input.csv","b444869c6d0f9ad64baeb001dcd60d433c07c90ca10b70a17d7b191fc602e499"):
    c,y=r["code"],int(r["year"])
    assert (c,y) not in annual
    T,F,G,H=[D(r[a]) for a in ("b_educ","b_educ_foreign","b_total_expend","b_total_expend_foreign")]
    tol=D("1.000001")
    assert G>0 and T>0 and 0<=F<=T and 0<=H<=G
    assert T<=G*tol and F<=H*tol and T-F<=(G-H)*tol
    annual[c,y]=dict(raw=(T,F,G,H),ratio=G/D(r["gdp_current_lcu_wdi"]),
                     sub=bool(r["b_subnat_spend_educ"]),wdi=D(r["deflator_wdi"] or 0),
                     weo=D(r["NGDP_D"] or 0))

old={}
for r in read("results/windows.csv","a680be24912638d149a0684c13c1da26445ac6661f4ffc8c00e0f5ba572104c4"):
    if r["flagged"]!="False" or r["price"] not in {"wdi","weo"}: continue
    key=r["code"],int(r["start"]),r["price"],r["sector"]
    assert key not in old and int(r["end"])==key[1]+3
    old[key]=r

def real(row,price):
    return tuple(v*100/row[price] for v in row["raw"])

def matches(a,b):
    return abs(a-b) <= max(D("1e-9"),abs(a)*D("1e-10"))

verified=set()
samples=defaultdict(dict)
miss=Counter()
for code in sorted({k[0] for k in annual}):
    for start in range(2009,2020):
        series=[annual.get((code,y)) for y in range(start,start+4)]
        if code=="STP": miss["STP"]+=1; continue
        if None in series: miss["gap"]+=1; continue
        if any(not D(".5")<=b["ratio"]/a["ratio"]<=2 for a,b in zip(series,series[1:])):
            miss["perimeter"]+=1
            continue
        for price in ("wdi","weo"):
            if min(x[price] for x in series)<=0:
                miss[price]+=1
                continue
            k=code,start
            samples[price][k]=series
            left,right=real(series[0],price),real(series[-1],price)
            for offset,sector in [(0,"education"),(2,"government")]:
                key=(*k,price,sector)
                ref=old[key]
                verified.add(key)
                A,B=left[offset:offset+2]
                C,D1=right[offset:offset+2]
                for idx,(a,b) in enumerate(((A,B),(C,D1))):
                    for pos,value in zip("TFR",(a,b,a-b)):
                        assert matches(value,D(ref[pos+str(idx)])),(key,pos,idx)
                for field,delta in [("total",C-A),("foreign",D1-B),("residual",(C-D1)-(A-B))]:
                    assert matches(delta*100/A,D(ref[field])),(key,field)
                    assert sign(delta,A)=={-1:"-",0:"0",1:"+"}[int(ref[field[0]+"_sign"])],(key,field)
assert set(old)==verified
recovered=Counter()
for c,t in samples["wdi"]:
    a=old[c,t,"wdi","education"]
    if a["f_sign"]=="-1": recovered[a["t_sign"]]+=1
assert recovered["1"]==116 and sum(recovered.values())==164
print("Jules | prior WDI and WEO rows verified before comparisons",len(verified))
print("Retained WDI periods/systems",size(samples["wdi"]),"WEO",size(samples["weo"]))
print("Original foreign falls by education direction",sorted(recovered.items()))
print("Frame misses by first reason or missing price",sorted(miss.items()))

# Independent check. Predict endpoint levels at the old fractions, then
# subtract the actual baseline. Cross-products check both share directions.
def extended(vals):
    t,f,g,h=vals
    e,b=t-f,g-h
    return t,f,g,h,e,b,b-e

def short(k):
    return f"{k[0]}-{k[1]}"

labels="foreign actual fixed other education residual".split()
def audit(price):
    rows={}
    bad=defaultdict(set)
    for key,series in samples[price].items():
        ok=True
        for i,r in enumerate(series):
            t,f,g,h,e,b,o=extended(r["raw"])
            for fault,failed in zip(("B<=0","E<0","O<0","F>H"),(b<=0,e<0,o<0,f>h)):
                if failed:
                    bad[fault].add((key[0],key[1]+i))
                    ok=False
        if not ok: continue
        t,f,g,h,e,b,o=extended(real(series[0],price))
        u,q,j,l,a,d,r=extended(real(series[-1],price))
        actual=u-t
        fixed=q+e*d/b-t
        other=q+e*r/o-t if o>0 else None
        share=(a*b-e*d)/b
        education=(u*g-t*j)/g
        assert matches(actual,(q-f)+e/b*(d-b)+share)
        assert matches(share,actual-fixed)
        if other is not None: assert matches((actual-other)*o/b,share)
        values=[q-f,actual,fixed,other,education,share]
        signs={k:sign(v,t) if v is not None else "?" for k,v in zip(labels,values)}
        rows[key]=dict(**signs,sub=len({s["sub"] for s in series})>1,
                       smallB=(20*b<g or 20*d<j),smallO=(20*o<b or 20*r<d),
                       material=100*abs(q-f)>=t)
    print(price,"annual faults",dict(bad),"omitted periods",len(samples[price])-len(rows))
    return rows

wdi,imf=audit("wdi"),audit("weo")
assert imf.keys()<=wdi.keys()
print("Signs denote changes. fixed holds E/B, other holds E/O, education=T/G, residual=E/B.")
print("Each count is periods/distinct systems. ? means benchmark undefined.")
for tag in ("sub","smallB","smallO"):
    seq=[k for k,v in wdi.items() if v[tag]]
    print(tag,size(seq)," ".join(map(short,seq)) or "-")

def select(rows,**req):
    return {k:r for k,r in rows.items() if all(r[label]==v for label,v in req.items())}

def grid(rows,x,y):
    print("Rows",x,"columns",y,"- 0 + ?" if y=="other" else "- 0 +")
    for i in "-0+":
        print(i,*(size(select(rows,**{x:i,y:j})) for j in ("-0+?" if y=="other" else "-0+")))

def summarize(rows,label):
    print(label,size(rows))
    for i,j in [("-","+"),("+","-")]:
        part=select(rows,foreign=i,actual=j)
        print(" F"+i,"T"+j,size(part),"fixed - 0 +",
              *(size(select(part,fixed=v)) for v in "-0+"))

for s in "-0+":
    part=select(wdi,foreign=s)
    print("\nForeign",s,size(part))
    grid(part,"actual","fixed")
    grid(part,"actual","other")
    grid(part,"actual","education")
    grid(part,"actual","residual")
print("\nOverall")
grid(wdi,"fixed","other")
different=[k for k,r in wdi.items() if r["fixed"]!=r["other"] and r["other"]!="?"]
print("Different benchmark signs",size(different)," ".join(map(short,different)) or "-")
for i,j in [("-","+"),("+","-")]:
    sub=select(wdi,foreign=i,actual=j)
    print("\nF"+i,"T"+j,size(sub))
    for label in ("other","education","residual"):
        grid(sub,"fixed",label)
    print("Joint signs in order fixed, other, T/G, E/B")
    groups=defaultdict(list)
    for k,r in sub.items():
        groups["".join(r[q] for q in labels[2:])].append(k)
    for name,keys in sorted(groups.items()):
        print(name,size(keys)," ".join(map(short,keys)))
    # Each row in the resampling matrix denotes one entire system.
    ids=sorted({k[0] for k in sub})
    per=np.array([[sum(k[0]==c and r["fixed"]==s for k,r in sub.items())
                   for s in "-0+"] for c in ids],float)
    per=per/per.sum(axis=1)[:,None]
    print("Equal-system fractions by fixed sign, interval, and deletion extremes")
    if len(ids)>=12:
        draws=np.random.default_rng(303912).integers(len(ids),size=(19999,len(ids)))
        ci=np.quantile(per[draws].mean(axis=1),[.025,.975],axis=0)
        omit=(per.sum(axis=0)-per)/(len(ids)-1)
        for n,s in enumerate("-0+"):
            print(s,*(f"{v:.9f}" for v in (per.mean(axis=0)[n],*ci[:,n],omit[:,n].min(),omit[:,n].max())))
    else: print("Small sample",per.mean(axis=0))

print("\nSensitivity")
summarize(wdi,"All")
for feature in ("sub","smallB","smallO"):
    summarize(select(wdi,**{feature:False}),"Exclude "+feature)
summarize(select(wdi,smallB=False,smallO=False),"Exclude either small denominator")
summarize(select(wdi,sub=False,smallB=False,smallO=False),"Exclude both warnings")
summarize({k:r for k,r in wdi.items() if k[1]+3<2020},"End by 2019")
summarize(select(wdi,material=True),"Foreign movement at least 1%")
used=set()
disjoint={}
for k in sorted(wdi):
    years={(k[0],k[1]+i) for i in range(4)}
    if used.isdisjoint(years):
        used.update(years)
        disjoint[k]=wdi[k]
summarize(disjoint,"Earliest fully disjoint")
summarize({k:wdi[k] for k in imf},"WDI common")
summarize(imf,"WEO common")
for field in labels:
    flips=[k for k in imf if imf[k][field]!=wdi[k][field]]
    print(field,"changed by deflator",size(flips)," ".join(map(short,flips)) or "-")
print("WDI decomposition for old-share misses among F-/T+, F+/T- and all benchmark disagreements.")
print("Code-start, actual, foreign, budget size, education share term, old share, old E/O")
print("Units are percentage points of starting education expenditure.")
for key,row in wdi.items():
    if key not in different and not (row["actual"]!=row["fixed"] and
            row["foreign"]+row["actual"] in ("-+","+-")): continue
    first,*_,last=samples["wdi"][key]
    t,f,g,h,e,b,o=extended(real(first,"wdi"))
    u,q,j,l,a,d,r=extended(real(last,"wdi"))
    # Present changes computed along the original path for comparison to level tests.
    scale=e*(d-b)/b
    adjusted=d*(a/d-e/b)
    alternative=q-f+e*(r-o)/o if o else None
    items=(u-t,q-f,scale,adjusted,q-f+scale,alternative)
    print(short(key),*("?" if x is None else f"{x*100/t:.6f}" for x in items))
print("Observed expenditures can change source labels without any reallocation.")
print("Fixed and other use related denominators. Neither benchmark identifies a government response.")
