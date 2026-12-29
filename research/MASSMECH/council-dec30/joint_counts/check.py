"""Independent audit by Jules. python3 -B check.py PATH_TO_TRAJECTORIES >check.txt"""
import csv, sys, hashlib, gzip
from collections import Counter,defaultdict
from fractions import Fraction as Q
from pathlib import Path

if not __debug__: raise RuntimeError("Run with assertions enabled")
base=Path(sys.argv[1])
manifest=Path(__file__).with_name("INPUTS.sha256")
digests={name:sha for sha,name in (s.split() for s in manifest.read_text().splitlines())}
def read(name):
    p=base/name
    assert hashlib.sha256(p.read_bytes()).hexdigest()==digests[name]
    with (gzip.open(p,"rt",newline="") if name.endswith(".gz") else p.open(newline="")) as f:
        yield from csv.DictReader(f)

def key(r):
    return r["stage"],r["code"],int(r["year"])
def val(s):
    return Q(s) if s else None
def close(q,x):
    return abs(float(q)-float(x))<max(1e-7,abs(float(x))*1e-10)  # archive reports 11 significant digits

fields=("roll","age","staff")
counts={}
incomes=set()
for r in read("data/panel.csv.gz"):
    assert key(r) not in counts
    if r['income'] and Q(r['income'])>0: incomes.add(key(r))
    counts[key(r)]=tuple(val(r[f]) if r[f] else None for f in fields),tuple(r[f+"_flag"].strip() for f in fields)
structure={}
for r in read("data/school_structure.csv.gz"):
    assert key(r) not in structure
    structure[key(r)]=val(r["entry"]),val(r["duration"])

levels=("primary","lower","upper","tertiary")
rows={}
flags=defaultdict(Counter)
for r in read("results/transition_cases.csv"):
    k=key(r)
    s,c,y=k
    assert k not in rows and 2002<=y<=2021
    ((p,a,h),flag1),((q,b,j),flag2)=counts[k],counts[s,c,y+3]
    assert min(p,a,q,b)>0
    diff=100*(q*a-p*b)/(a*b)
    cls="up" if diff>=3 else "down" if diff<=-3 else "flat"
    assert cls==r["outcome"] and close(diff,r["change"]) and close(q-p,r["droll"]),(k,cls,r["outcome"],float(diff),r["change"],float(q-p),r["droll"])
    assert close(100*p/a,r["ratio"]) and close(100*q/b,r["end_ratio"])
    staff=j/h if h and j and min(h,j)>0 else None
    src="upper" if s=="tertiary" else s
    years=[structure.get((src,c,y+i),(None,None)) for i in range(4)]
    stable=len(set(years))==1 and all(v and v>0 for v in years[0])
    clean=staff is not None and stable and not any(flag1+flag2)
    for end in (flag1,flag2):
        for fld,f in zip(fields,end):
            if f: flags[s][fld+"/"+f]+=1
    rows[k]=dict(d=diff,p=q/p,h=staff,a=b/a,cat=cls,clean=clean,prior=r["prior"])
eligible=set()
for s,c,y in incomes:
    if 2002<=y<=2021 and all(all(counts[s,c,i][0][:2]) for i in (y-4,y-1,y,y+3)):
        eligible.add((s,c,y))
assert len(rows)==8184 and set(rows)==eligible
for (s,c,y),r in rows.items():
    p,a,h=counts[s,c,y-4][0]
    q,b,j=counts[s,c,y-1][0]
    prior=100*(q/b-p/a)
    assert r["prior"]==("up" if prior>=3 else "down" if prior<=-3 else "flat")
pairs=defaultdict(list)
members=defaultdict(set)
for r in read("results/pairs.csv"):
    typ,s,y=r["kind"],r["stage"],int(r["year"])
    if typ not in ("main","tight","region"): continue
    left,right=[(s,r[side],y) for side in ("left","right")]
    for k,side in zip([left,right],["left","right"]):
        assert k not in members[typ] and rows[k]["prior"]==r["prior"]
        members[typ].add(k)
        assert rows[k]["cat"]==r[side+"_outcome"] and close(rows[k]["d"],r[side+"_change"])
    disc=rows[left]["cat"]!=rows[right]["cat"]
    assert disc==(r["discordant"]=="True")
    higher,lower=sorted([left,right],key=lambda k:rows[k]["d"],reverse=True)
    pairs[typ].append((higher,lower,disc))
assert len(pairs["main"])==2701 and sum(d for _,_,d in pairs["main"])==1336
print("Four hashes, 8184 eligibility keys and outcome categories, 2701 main pairs, 1336 discordant verified.")
print("Eligibility rebuilt with positive starting income and pupils and age counts at the four original dates. No rematching.")
print("Counts use roll divided by official stage age population. Missing or nonpositive staff remain unknown.")
print("Bounds use all qualifying windows or ranked pairs. Only an eligible pupil change permits an unknown joint success.")
print("Flags count endpoint occurrences in windows, including repeats.")
for s in levels: print(s,sorted(flags[s].items()))
print("Clean needs unflagged endpoints and four annual positive stable durations and entry ages.")
print("Structure carries no separate flags. Upper secondary is only a proxy for tertiary structure.")
up,down=Q(102,100),Q(98,100)

def bounds(x,y):
    return int(x and y is True),int(x and y is not False)

def individual(group,keys):
    outcomes=Counter()
    means=defaultdict(list)
    for k in keys:
        r=rows[k]
        p,h=r["p"],r["h"]
        positive=p>=up
        teacher=(h>=up) if h is not None else None
        outcomes["missing" if teacher is None else "both" if positive and teacher else
                 "pupil" if positive else "staff" if teacher else "neither"]+=1
        plus=bounds(positive,teacher)
        minus=bounds(p<=down,(h<=down) if h is not None else None)
        means[k[1]].append(plus+minus)
    assert sum(outcomes.values())==len(keys)
    if keys and all(rows[k]["d"]<=0 for k in keys):
        assert all(rows[k]["a"]>=rows[k]["p"] for k in keys)
    totals=[sum(a[i] for rr in means.values() for a in rr) for i in range(4)]
    equal=[sum(sum(a[i] for a in rr)/len(rr) for rr in means.values())/len(means)
           for i in range(2)] if means else []
    print(group,len(keys),len(means),*(outcomes[v] for v in ("both","pupil","staff","neither","missing")),
          *totals,*(f"{n:.6f}" for n in equal))

print("\nIndividuals: periods systems both pupil-only staff-only neither missing-staff")
print("then joint 2% growth lower upper, joint 2% fall lower upper, growth bounds averaged by system.")
for s in levels:
    ks=[k for k in rows if k[0]==s]
    for group,keep in [("all",lambda k:True),("pause",lambda k:rows[k]["cat"]=="flat"),
        ("nonpositive",lambda k:rows[k]["d"]<=0),
        ("nonpositive_ageUp",lambda k:rows[k]["d"]<=0 and rows[k]["a"]>1),
        ("stable_nonpositive",lambda k:rows[k]["d"]<=0 and rows[k]["clean"]),
        ("stable_pause",lambda k:rows[k]["cat"]=="flat" and rows[k]["clean"]),
        ("to2019_pause",lambda k:k[2]+3<=2019 and rows[k]["cat"]=="flat"),
        ("to2019_nonpositive",lambda k:k[2]+3<=2019 and rows[k]["d"]<=0),("up",lambda k:rows[k]["cat"]=="up"),
        ("down",lambda k:rows[k]["cat"]=="down"),("matched",lambda k:k in members["main"]),
        ("unmatched",lambda k:k not in members["main"]),("clean",lambda k:rows[k]["clean"]),
        ("to2019",lambda k:k[2]+3<=2019)]:
        individual(s+"/"+group,[k for k in ks if keep(k)])

def rank_summary(name,items,omit=False):
    tied=0
    codes=set()
    freq=Counter()
    detail=[]
    for hk,lk,_ in items:
        a,b=rows[hk],rows[lk]
        if a["d"]==b["d"]:
            tied+=1
            continue
        codes.update((hk[1],lk[1]))
        p=a["p"]>b["p"]
        revp=a["p"]<b["p"]
        if a["h"] is None or b["h"] is None:
            h=revh=None
            freq["missing"]+=1
        else:
            h=a["h"]>b["h"]
            revh=a["h"]<b["h"]
            freq["both" if p and h else "pupil" if p else "staff" if h else "neither"]+=1
        detail.append((hk[1],lk[1],*bounds(p,h),*bounds(revp,revh),
                       *bounds(a["p"]>=up,a["h"]>=up if a["h"] is not None else None)))
    out=[sum(rr[n] for rr in detail) for n in range(2,8)]
    assert sum(freq.values())==len(detail) and out[0]==freq["both"]
    print(name,len(detail),len(codes),tied,*(freq[v] for v in ("both","pupil","staff","neither","missing")),
          *out,"yes" if 2*out[0]>len(detail) else "no" if 2*out[1]<len(detail) else "open")
    if omit:
        ratios=[]
        for code in sorted(codes):
            left=[a for a in detail if code not in a[:2]]
            if left: ratios.append([sum(r[i] for r in left)/len(left) for i in (2,3)])
        if ratios:
            print("  omission min/max lower then upper",*(f"{f(col):.6f}" for col in zip(*ratios) for f in (min,max)))
print("\nPairs: ranked systems ratio-ties both pupil-only staff-only neither missing-either")
print("then joint lead bounds, reverse joint lead bounds, higher partner actual 2% joint growth bounds, majority.")
for sample,typ in [("main","main"),("clean","main"),("to2019","main"),("tight","tight"),("region","region")]:
    for s in levels:
        ks=[(a,b,d) for a,b,d in pairs[typ] if a[0]==s and
            (sample!="clean" or rows[a]["clean"] and rows[b]["clean"]) and
            (sample!="to2019" or a[2]+3<=2019)]
        for diff in (False,True):
            rank_summary(sample+"/"+s+("/discordant" if diff else "/all"),
                         [k for k in ks if k[2] or not diff],sample=="main")
