"""Recheck the 2020 CVTS compatibility experiment with exact arithmetic. No network access."""
import argparse
import csv
from fractions import Fraction as F
import hashlib
from itertools import combinations
import json
from pathlib import Path
import sys

SHA = "924203a7a06f3ef0b4077a8af0619413d23a44b8752d1f9d1fe5cfc9338b2315"
PLAN = "b9c104704720b0ec1ad94799a68430a695b5c572ec09c01948cc78316b983e8e"
CELLS = ("both", "adequate_only", "recruit_only", "neither")


def bounds(a, r, m):
    # Marginal shares as percentages. Excluded weight can differ across items.
    def interval(x):
        return max(0, x-F(1,20))*(1-m), min(100, x+F(1,20))*(1-m)+100*m
    (al, ah), (rl, rh) = interval(a), interval(r)
    # Boundaries of the marginal rectangle and both change lines.
    lines = [(1,0,al),(1,0,ah),(0,1,rl),(0,1,rh),(1,1,100),(1,-1,0)]
    feasible = set()
    for (i,j,k),(p,q,s) in combinations(lines,2):
        d = i*q-j*p
        if not d:
            continue
        x, y = F(k*q-j*s,d), F(i*s-k*p,d)
        if not (al <= x <= ah and rl <= y <= rh):
            continue
        for joint in (0, x, y, x+y-100):
            v = (joint, x-joint, y-joint, 100-x-y+joint)
            if min(v)>=0:
                assert sum(v)==100
                feasible.add(v)
    return tuple((min(c), max(c)) for c in zip(*feasible))


def read(data):
    assert hashlib.sha256(data).hexdigest()==SHA
    j = json.loads(data, parse_float=F)
    assert j['extension']['id']=="TRNG_CVT_02S"
    # Decode flat positions from the last dimension backwards and retain empty cells.
    reverse = {dim: {i:name for name,i in j["dimension"][dim]["category"]["index"].items()}
               for dim in j["id"]}
    decoded = {}
    total = 1
    for size in j["size"]:
        total *= size
    for flat in range(total):
        k, coords = flat, {}
        for dim, size in zip(reversed(j["id"]),reversed(j["size"])):
            k, at = divmod(k, size)
            coords[dim] = reverse[dim][at]
        if (coords["freq"],coords["size_emp"],coords["unit"],coords["time"]) != ("A","TOTAL","PC","2020"):
            continue
        if coords["reason"] in ("QLF_COR","RECR_SKIL_ND"):
            decoded[coords["geo"],coords["reason"]] = (j["value"].get(str(flat)),j["status"].get(str(flat),""))
    assert len(decoded)==66
    for geo in reverse["geo"].values():
        a,fa = decoded[geo,"QLF_COR"]
        r,fr = decoded[geo,"RECR_SKIL_ND"]
        if geo in {"EU28","EU27_2020"}:
            subset="aggregate"
        elif None in (a,r) or {fa,fr}-{"","b"}:
            subset="exclude"
        elif fa or fr:
            subset="break"
        else:
            subset="primary"
        yield geo,subset,a,fa,r,fr


def compare(folder, data, report, tipping):
    """Independent comparison against an optional published set of CSV files."""
    def rows(filename):
        with (folder / filename).open(encoding="utf-8-sig", newline="") as table:
            return list(csv.DictReader(table))

    cases = {g:(a,fa,r,fr) for g,subset,a,fa,r,fr in data if subset != "aggregate"}
    coverage = rows("coverage.csv")
    assert len(coverage)==len(cases)==len({row["code"] for row in coverage})
    for row in coverage:
        assert cases[row["code"]]==(F(row["adequate"]) if row["adequate"] else None, row["flag_a"],
                                     F(row["recruit"]) if row["recruit"] else None, row["flag_b"])
    samples={"main":"primary", "include_break":"with_breaks"}
    seen=set()
    for row in rows("bounds.csv"):
        key=(samples[row["sample"]],int(row["omission_pct"]))
        geo=row["code"]
        assert (key,geo) not in seen
        seen.add((key,geo))
        for label, pair in zip(CELLS,report[key][geo]):
            assert (F(row[label+"_low"]),F(row[label+"_high"]))==pair,(key,geo,label)
        assert abs(F(row["tipping_pct"])-tipping[geo])<=F(1,2000000)
    assert len(seen)==sum(len(g) for g in report.values())
    checked=set()
    for row in rows("summary.csv"):
        key=(samples[row["sample"]],int(row["omission_pct"]))
        assert key not in checked
        checked.add(key)
        group=report[key]
        assert int(row["systems"])==len(group)
        for i,label in enumerate(CELLS):
            assert int(row[label+"_forced"])==sum(cells[i][0]>0 for cells in group.values())
        assert int(row["exclusive_possible"])==sum(cells[0][0]==0 for cells in group.values())
    assert checked==set(report)
    print("Verified",len(coverage),"scope rows,",len(seen),"bounds rows,",len(checked),"summaries.",file=sys.stderr)


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("source",type=Path,help="Frozen Eurostat cv2020.json")
    parser.add_argument("--compare",type=Path,help="Optional directory containing council results")
    args=parser.parse_args()
    plan=Path(__file__).resolve().parents[1]/"hiring_reasons"/"PLAN.md"
    if plan.is_file():
        assert hashlib.sha256(plan.read_bytes()).hexdigest()==PLAN
    data=list(read(args.source.read_bytes()))
    assert len(data)==33
    out=csv.writer(sys.stdout,lineterminator="\n")
    out.writerow(["geo","scope","adequate","a_status","recruit","r_status","omit_pct",
                  "exclusivity_threshold_pct"]+[k+"_"+t for k in CELLS for t in ("min","max")])
    report={}
    tipping={}
    for geo,subset,a,fa,r,fr in data:
        first=[geo,subset,None if a is None else float(a),fa,None if r is None else float(r),fr]
        if subset in ("aggregate","exclude"):
            out.writerow(first+[""]*10)
            print(first,file=sys.stderr)
            continue
        minimum_sum=max(0,a-F(1,20))+max(0,r-F(1,20))
        threshold=1-F(100,minimum_sum) if minimum_sum>100 else F(0)
        tipping[geo]=threshold*100
        assert bounds(a,r,threshold)[0][0]==0
        for pct in (0,10,30):
            cells=bounds(a,r,F(pct,100))
            assert len(cells)==4 and ((cells[0][0]==0)==(threshold*100<=pct))
            out.writerow(first+[pct,format(float(100*threshold),".9f")]+[float(x) for c in cells for x in c])
            for name in (["primary","with_breaks"] if subset=="primary" else ["with_breaks"]):
                report.setdefault((name,pct),{})[geo]=cells
    if args.compare:
        compare(args.compare,data,report,tipping)
    for key,group in sorted(report.items()):
        print(*key,len(group),"positive minima",*[sum(row[i][0]>0 for row in group.values()) for i in range(4)],
              "positive maxima",*[sum(row[i][1]>0 for row in group.values()) for i in range(4)],
              "exclusive possible",",".join(k for k,v in group.items() if v[0][0]==0),file=sys.stderr)


if __name__=="__main__":
    main()
