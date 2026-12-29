"""Jules | Run python3 -B check.py TABLE71.xlsx AMS.pdf >check.txt"""
import hashlib
import os
import re
import sys
from fractions import Fraction
from pathlib import Path

for key in ("OMP_NUM_THREADS", "VECLIB_MAXIMUM_THREADS", "OPENBLAS_NUM_THREADS",
            "NUMEXPR_NUM_THREADS", "MKL_NUM_THREADS"):
    os.environ[key] = "1"

import openpyxl
import pymupdf

if not __debug__:
    raise RuntimeError("Use Python without optimization to run these checks.")

book, report = map(Path, sys.argv[1:])
for path, key in [(book, "eb098252de1271c07e7ae03d28dd648ea5a60c3f99b036e7c39b92c092dd1e05"),
                  (report, "e4e0cb65667ed4ba13c24c346464697fc4a9d8133717e6ad20b1787bf541417c")]:
    assert hashlib.sha256(path.read_bytes()).hexdigest() == key
    print("Source SHA-256 verified", key)


def german():
    wb = openpyxl.load_workbook(book, read_only=True, data_only=True)
    assert wb.sheetnames == ["Übersicht"]
    rows = dict(enumerate(wb.active.iter_rows(max_row=27, max_col=13, values_only=True), 1))
    wb.close()
    cols = "DGIJKLM"
    assert "30.09.2024" in rows[1][1]
    assert [rows[6][ord(c)-65] for c in "DGIKLM"] == [
        "Insgesamt", "unbesetzt", "Insgesamt", "total", "mit Alternative", "unversorgt"]
    assert "NAA" in rows[4][9] and rows[4][10] == "erfolglos"
    assert rows[26][1] == "nicht zuzuordnen" and rows[27][1] == "insgesamt"
    print("\nBIBB Table 71, 30 September 2024. D offer, G vacancies, I extended demand,")
    print("J contracts, K unsuccessful, L alternative, M unplaced without alternative.")
    print("Row | Land | D G I J K L M | D-J-G I-J-K K-L-M")
    records = {}
    for i in [*range(8, 24), 26, 27]:
        r = rows[i]
        raw = {c:r[ord(c)-65] for c in cols}
        if i == 26:
            assert raw["J"] == "."
            raw["J"] = None
        assert all(type(n) is int and n >= 0 and n % 3 == 0 for n in raw.values() if n is not None)
        assert [c for c,v in raw.items() if v is None] == (["J"] if i == 26 else [])
        diffs = []
        for a,b,c in ("DJG", "IJK", "KLM"):
            if raw[b] is None:
                diffs.append("unknown")
            else:
                e = raw[a] - raw[b] - raw[c]
                assert abs(e) <= 6
                diffs.append(e)
        print(i, "|", r[1], "|", *raw.values(), "|", *diffs)
        records[i] = raw
    print("Column | national | assigned | national-assigned | unassigned | residual less unassigned")
    for c in cols:
        assigned = sum(records[i][c] for i in range(8,24))
        national, unknown = records[27][c], records[26][c]
        rem = national - assigned
        print(c, national, assigned, rem, unknown, "unknown" if unknown is None else rem - unknown)
    print("None denotes the printed dot at J26. No contract flow enters pairing.")
    states = {rows[i][1]: records[i] for i in range(8,24)}
    assert len(states) == 16 and all(states)
    for col in ("M","K"):
        national_gap = records[27]["G"] - records[27][col]
        assigned_gap = sum(r["G"]-r[col] for r in states.values())
        print("\nG minus",col,"national including unassigned",national_gap,
              "assigned only",assigned_gap)
        if national_gap * assigned_gap < 0:
            print("The larger side changes when records without a named state enter the total.")
        compare("Germany G against "+col, {s:(r["G"],r[col]) for s,r in states.items()}, 2)


def austrian():
    names = "Burgenland Kärnten Niederösterreich Oberösterreich Salzburg Steiermark Tirol Vorarlberg Wien".split()
    stocks = []
    with pymupdf.open(report) as pdf:
        intro = " ".join(pdf[0].get_text().split())
        assert "Ende September 2024" in intro
        for j, title in enumerate(("Lehrstellensuchende ohne Einstellzusage","offene Lehrstellen"),1):
            page = pdf[j]
            text = " ".join(page.get_text().split())
            assert f"Tabelle {j}: Bestand sofort verfügbare {title} September 2024 Jahresdurchschnitt 2023" in text
            words = page.get_text("words")
            vals = {}
            for name in ["gesamt", *names]:
                y, = [w[1] for w in words if w[4] == name and w[0]<90 and 167<w[1]<335]
                # First Bestand column, right edge in PDF points. Check against linear text too.
                label, = [w[4] for w in words if abs(w[1]-y)<1.5 and 248<w[2]<253]
                assert re.fullmatch(r"\d{1,3}(?:\.\d{3})*", label)
                assert name+" "+label+" " in text
                vals[name] = int(label.replace(".",""))
            total = vals.pop("gesamt")
            assert f"{total:,}".replace(",",".") in intro
            print("\nAMS September 2024, Table",j,title)
            print("National, assigned, national-assigned",total,sum(vals.values()),total-sum(vals.values()))
            assert total == sum(vals.values())
            stocks.append(vals)
    a,v = stocks
    compare("Austria, table 2 against table 1", {s:(v[s],a[s]) for s in names}, 0)


def metrics(pairs):
    V,A = map(sum,zip(*pairs))
    N = min(V,A)
    R = sum(min(p) for p in pairs)
    S = sum(max(v-a,0) for v,a in pairs)
    D = sum(max(a-v,0) for v,a in pairs)
    assert N-R == min(S,D) and (V-R,A-R) == (S,D)
    return V,A,N,R,S,D


def compare(case, table, delta):
    print("\n"+case)
    print("State | vacancies | seekers | both positive | larger side | within-state pairs | V-A")
    groups = {k:[] for k in ("both","V","A","tie")}
    fragile = []
    possibilities = []
    guaranteed_both = possible_both = 0
    lows, highs = [], []
    for name,(v,a) in table.items():
        side = "V" if v>a else "A" if v<a else "tie"
        both = min(v,a)>0
        if both:
            groups["both"].append(name)
        groups[side].append(name)
        print(name,"|",v,a,both,side,min(v,a),v-a)
        vl,al = max(0,v-delta),max(0,a-delta)
        vh,ah = v+delta,a+delta
        lows.append((vl,al))
        highs.append((vh,ah))
        guaranteed_both += min(vl,al)>0
        possible_both += min(vh,ah)>0
        outcomes = {label for label,ok in (("V",vh>al),("A",ah>vl),("tie",vl<=ah and al<=vh)) if ok}
        possibilities.append(outcomes)
        if (min(vl,al)>0) != (min(vh,ah)>0) or len(outcomes)>1:
            fragile.append((name,vl-ah,vh-al,sorted(outcomes)))
    for group,names in groups.items():
        print(group,len(names),", ".join(names) or "-")
    V,A,N,R,S,D = metrics(list(table.values()))
    print("Assigned V A",V,A)
    print("N R N-R R/N",N,R,N-R,f"{R/N:.9f}")
    print("Remaining V A if unrestricted",V-N,A-N)
    print("Remaining V A within states (total surpluses, total deficits)",S,D)
    if delta:
        print("Fragile sign or joint presence at +/-2 (name, V-A limits, possible classifications)",fragile)
        print("Range both",guaranteed_both,possible_both)
        for label in ("V","A","tie"):
            print("Range",label,sum(opts == {label} for opts in possibilities),sum(label in opts for opts in possibilities))
        _,_,nl,rl,_,_ = metrics(lows)
        _,_,nh,rh,_,_ = metrics(highs)
        # Bound min(S,D) by bounding each of S,D with its own extrema.
        _,_,_,_,sl,dh = metrics([(vl,ah) for (vl,al),(vh,ah) in zip(lows,highs)])
        _,_,_,_,sh,dl = metrics([(vh,al) for (vl,al),(vh,ah) in zip(lows,highs)])
        print("Conservative N",nl,nh,"R",rl,rh,"N-R",min(sl,dl),min(sh,dh))
        qlo,qhi = Fraction(rl,nh),min(Fraction(1),Fraction(rh,nl))
        print("Conservative R/N",qlo,qhi,"approximately",f"{float(qlo):.9f}",f"{float(qhi):.9f}")


german()
austrian()
print("\nThese assigned-state ceilings assume immediate pairing and interchangeable positions.")
print("Actual feasible counts could be zero. Registration alone identifies neither funding nor motivation.")
print("The German perturbation does not cover estimation error. State labels do not measure commuting.")
