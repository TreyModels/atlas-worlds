"""Independent reconstruction of the published Eurostat aggregates used in PLAN.md.

python3 -B check.py graduates.json teachers.json
"""
from collections import Counter, defaultdict
from hashlib import sha256
from itertools import product
import json
import math
from pathlib import Path
from statistics import mean
import sys

import numpy as np

HASH_G = "392dc9e55f63f2475a2fff80f12a5bead8f985d5a0ee8cf64002b20ec889f840"
HASH_T = "1a356a9fa358fdc0cbfbdc4c85cb3df2f23c0015d02ee33887178aa75046cb1b"
FIELDS = ("F0113", "F09", "F01", "TOTAL")
AGES = ("Y_LT25", "Y25-29", "TOTAL")
YEARS = range(2017, 2023)


def read(path, digest, axis, level):
    raw = Path(path).read_bytes()
    if sha256(raw).hexdigest() != digest:
        raise ValueError("Incorrect snapshot for " + axis)
    obj = json.loads(raw)
    assert obj["id"] == ["freq", "unit", "isced11", axis, "sex", "geo", "time"]
    keys = []
    for field, size in zip(obj["id"], obj["size"]):
        index = obj["dimension"][field]["category"]["index"]
        assert set(index.values()) == set(range(size))
        keys.append(sorted(index, key=index.get))
    assert keys[:3] == [["A"], ["NR"], [level]] and keys[4] == ["T"]
    assert set(map(str, range(2015, 2026))) <= set(keys[-1])
    systems = set(keys[-2]) - {"EU27_2020", "EU28"}
    data = {}
    # Expand the entire rectangular grid in JSON-stat order, including empty addresses.
    for pos, (_, _, _, category, _, area, year) in enumerate(product(*keys)):
        if area in systems:
            data[area, int(year), category] = (
                obj["value"].get(str(pos)), obj["status"].get(str(pos), ""))
    print(axis, digest, obj["updated"], level, "annual NR sex T", len(systems), "systems")
    print("Years", *keys[-1])
    return systems, data


def eligibility(g, t, code, y):
    errors = set()
    values = {}
    for label, src, dates, categories in (
        ("G", g, (y, y + 1), FIELDS),
        ("T", t, range(y - 2, y + 4), AGES),
    ):
        for year in dates:
            a = {}
            for category in categories:
                value, flag = src.get((code, year, category), (None, ""))
                if flag:
                    errors.add(label + "_flag_" + flag)
                if value is None:
                    errors.add(label + "_missing")
                elif not math.isfinite(value) or value < 0 or (category == "TOTAL" and value == 0):
                    errors.add(label + "_invalid")
                else:
                    a[category] = value
            if len(a) != len(categories):
                continue
            if label == "G":
                if a["F0113"] > a["F01"] or a["F01"] + a["F09"] > a["TOTAL"]:
                    errors.add("G_inconsistent")
            else:
                a["U30"] = a["Y_LT25"] + a["Y25-29"]
                if a["U30"] > a["TOTAL"]:
                    errors.add("T_inconsistent")
            values[label, year] = a
    return errors, values


def changes(values, t, code, y):
    ages = [t[code, year, "UNK"] for year in range(y - 2, y + 4)]
    def delta(label, field, start):
        return values[label, start + 1][field] - values[label, start][field]
    grad = [delta("G", field, y) for field in FIELDS]
    staff = {key: [delta("T", key, yr) for yr in (y - 2, y, y + 2)] for key in ("U30", "TOTAL")}
    return code, y, grad, staff, ages


def agrees(a, b):
    return int(a * b > 0)


def score(rows, age="U30"):
    by_country = defaultdict(list)
    for code, _, grad, staff, _ in rows:
        early, _, late = staff[age]
        dif = [agrees(x, late) - agrees(x, early) for x in grad]
        by_country[code].append([*dif, dif[0] - dif[1]])
    return {k: [mean(c) for c in zip(*by_country[k])] for k in sorted(by_country)}


def report(label, rows):
    out = [label, len(rows), len({x[0] for x in rows})]
    for age in ("U30", "TOTAL"):
        out.extend(format(mean(c), ".12g") for c in zip(*score(rows, age).values()))
    print(*out)


def main(graduate, teacher):
    cg, g = read(graduate, HASH_G, "iscedf13", "ED5-8")
    ct, t = read(teacher, HASH_T, "age", "ED1")
    print("Graduates only", *sorted(cg - ct), "Teachers only", *sorted(ct - cg))
    selected, missing = [], Counter()
    print("Eligibility by date. Multiple reasons possible for any rejection.")
    for code in sorted(cg | ct):
        cells = []
        for y in YEARS:
            errors, values = eligibility(g, t, code, y)
            cells.append(str(y) + "=" + ("+".join(sorted(errors)) or "ok"))
            if errors:
                missing.update(errors)
            else:
                selected.append((values, t, code, y))
        print(code, *cells)
    print("Failures with overlaps", sorted(missing.items()))
    n = len({s[2] for s in selected})
    print("Eligible", n, "systems", len(selected), "rows", sorted(Counter(s[3] for s in selected).items()))
    if n < 20:
        raise SystemExit("Stop. Fewer than 20 eligible systems.")
    rows = [changes(*s) for s in selected]
    print("UNK windows positive, missing, flagged (may overlap)",
          sum(any(v is not None and v > 0 for v, _ in a) for *_, a in rows),
          sum(any(v is None for v, _ in a) for *_, a in rows),
          sum(any(flag for _, flag in a) for *_, a in rows))
    print("Changes G F0113 F09 F01 TOTAL then U30 and TOTAL each earlier concurrent later")
    for code, y, grad, staff, _ in rows:
        print(code, y, *grad, *staff["U30"], *staff["TOTAL"])
    print("F0113 tied at zero", [(code, y) for code, y, grad, _, _ in rows
                                  if grad[0] == 0 and g[code, y, "F0113"][0] == 0])
    print("Matches per window by field F0113 F09 F01 TOTAL. Each triplet earlier/concurrent/later.")
    for code, y, grad, staff, _ in rows:
        def matches(age):
            return ["".join(str(agrees(v, s)) for s in staff[age]) for v in grad]
        print(code, y, "U30", *matches("U30"), "TOTAL", *matches("TOTAL"))
    print("Age field timing: counts by graduate then staff sign, strict agreement")
    for age, i, j in product(("U30", "TOTAL"), range(4), range(3)):
        pairs = [(grad[i], staff[age][j]) for _, _, grad, staff, _ in rows]
        signs = Counter("".join("+" if x > 0 else "-" if x < 0 else "0" for x in pair) for pair in pairs)
        print(age, FIELDS[i], ("earlier", "concurrent", "later")[j],
              sorted(signs.items()), signs["++"] + signs["--"])
    S = score(rows)
    print("Sorted system scores U30", *FIELDS, "F0113_minus_F09")
    for code, vector in S.items():
        print(code, *vector)
    sample = np.array(list(S.values()), dtype=float)[:, [0, 4]]
    draws = np.random.default_rng(303966).choice(n, size=(19999, n), replace=True)
    dist = sample[draws].mean(axis=1)
    lower, upper = np.percentile(dist, [1.25, 98.75], axis=0, method="linear")
    print("Simultaneous pair: point, 1.25th and 98.75th percentiles, 19999 system draws")
    for j, item in enumerate(("F0113", "F0113_minus_F09")):
        print(item, *(format(x, ".17g") for x in (sample[:, j].mean(), lower[j], upper[j])))
    print("Clear positive on both", bool(np.all(lower > 0)))
    print("Upper bound negative for F0113 and for F0113_minus_F09 respectively", *(upper < 0).tolist())
    print("Subset rows countries then U30 and TOTAL each", *FIELDS, "F0113_minus_F09")
    report("all", rows)
    report("earliest", [next(r for r in rows if r[0] == code) for code in S])
    report("no_explicit_positive_UNK", [r for r in rows if not any(v is not None and v > 0 for v, _ in r[4])])
    report("opposite", [r for r in rows if r[2][0] * r[2][1] < 0])
    report("other", [r for r in rows if r[2][0] * r[2][1] >= 0])
    for y in YEARS:
        report("drop_" + str(y), [r for r in rows if r[1] != y])
    for code in S:
        report("drop_" + code, [r for r in rows if r[0] != code])


if __name__ == "__main__":
    main(*sys.argv[1:])
