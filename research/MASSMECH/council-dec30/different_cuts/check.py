"""Independently rebuild matched payer cuts from the OECD aggregate input.

Run: python3 -B check.py path/to/spending-offsets/accounts
Uses only Python's standard library and one process.
"""
from collections import Counter, defaultdict
from csv import DictReader
from decimal import Decimal as D
from fractions import Fraction
from hashlib import sha256
from itertools import product
from pathlib import Path
import sys

HASHES = {
    "balanced_dates.csv": "8d646826c2e7f3c127f6c5301e10d4f4f3c09753ca5df2b4a5334795acaef5cf",
    "oecd_input.csv": "6790b59825c0f3913f5b8694141b49d534d7b0b0078778526dd8877f8b41a41a",
}
LEVELS = ("primary", "secondary", "tertiary")
PAIRS = ((1, 2), (0, 1), (0, 2))
TINY = D("1e-10")
GAP = D("1e-8")


def rows(directory, filename):
    path = directory / filename
    if sha256(path.read_bytes()).hexdigest() != HASHES[filename]:
        raise ValueError("Unexpected input vintage: " + filename)
    with path.open(encoding="utf-8", newline="") as f:
        yield from DictReader(f)


def valid(r, keys):
    return all(r.get("flag_" + k) == "A" and r.get(k) != "" for k in keys)


def normal(r):
    return valid(r, "ghz") and all(D(r[k]) > 0 for k in "ghz")


def account(r, complete=False):
    if not normal(r) or D(r["g"]) + D(r["h"]) > D(r["z"]) + D("1.5"):
        return False
    for total, parts, limit in (("z", ("g", "private", "intl"), D(2)),
                                ("private", ("h", "other"), D("1.5"))):
        if valid(r, (total, *parts)):
            if abs(D(r[total]) - sum(D(r[p]) for p in parts)) > limit:
                return False
        elif complete:
            return False
    return True


def base_ok(panel):
    for level in panel:
        for r in (level[0], level[-1]):
            if not normal(r) or not r["population"] or D(r["population"]) <= 0:
                return False
            if D(r["g"]) + D(r["h"]) > D(r["z"]) + D("1.5"):
                return False
        if any(r.get("flag_" + k) == "B" for r in level[1:] for k in "ghz"):
            return False
    return True


def sign(x):
    return "+" if x > 0 else "-" if x < 0 else "0"


def metrics(level, unit, archived):
    # Original input is in millions of constant 2015 PPP dollars.
    endpoints = [level[0], level[-1]]
    scales = [D(1000000) / (D(x["population"]) if unit == "oecd" else D(1)) for x in endpoints]
    result = {}
    for key in "ghz":
        a, b = [D(x[key]) * scale for x, scale in zip(endpoints, scales)]
        delta = b - a if abs(b - a) > TINY * a else D(0)
        rate = 100 * delta / a
        sensitive = abs(delta) <= sum(scales) / 2
        result[key] = (delta, rate, sensitive)
        # Check the original rounded ledger only after reconstructing each quantity.
        for name, x in ((key + "0", a), (key + "1", b),
                        ("dtotal" if key == "z" else "d" + key, delta),
                        ("totalgrowth" if key == "z" else key + "growth", rate)):
            assert abs(x - D(archived[name])) <= max(D(1), abs(x)) * D("1e-9"), (archived["code"], name, x, archived[name])
        if key != "z":
            assert sensitive == (archived[key + "_round_sensitive"] == "True")
    initial = (D(endpoints[0]["g"]) + D(endpoints[0]["h"])) * scales[0]
    result["full"] = result["g"][0] + result["h"][0] >= -TINY * initial
    if result["g"][0] < 0:
        assert result["full"] == (archived["status"] == "full")
    return result


def rebuild(path):
    data, archive = {}, {}
    for r in rows(path, "oecd_input.csv"):
        key = (r["code"], int(r["year"]), r["stage"])
        assert key not in data
        data[key] = r
    for r in rows(path, "balanced_dates.csv"):
        key = (r["source"], r["code"], int(r["start"]), r["stage"])
        assert key not in archive and int(r["end"]) == key[2] + 3
        archive[key] = r
    periods = {(c, t) for u, c, t, s in archive if u == "oecd"}
    assert len(periods) == 73 and len({c for c, _ in periods}) == 16
    assert len(archive) == 6 * len(periods)
    def panel(c, t):
        return [[data.get((c, j, s), {}) for j in range(t, t+4)] for s in LEVELS]
    recovered = {(c, t) for c, t in {(c, t) for c, t, _ in data} if base_ok(panel(c, t))}
    assert recovered == periods, (recovered - periods, periods - recovered)
    for c, t in sorted(periods):
        p = panel(c, t)
        assert base_ok(p)
        strict = all(account(r) for level in p for r in level)
        complete = all(normal(r) for level in p for r in level) and all(
            account(level[k], True) for level in p for k in (0, -1))
        for unit in ("oecd", "national"):
            records = [archive[unit, c, t, stage] for stage in LEVELS]
            assert all((r["strict_three"] == "True") == strict and
                       (r["complete_three"] == "True") == complete for r in records)
            yield unit, c, t, strict, complete, [metrics(level, unit, r) for level, r in zip(p, records)]


def report(label, cases, detail):
    by = defaultdict(list)
    for c, t, lead, rose, full, total in cases:
        by[c].append(int(lead))
    shares = {c: Fraction(sum(x), len(x)) for c, x in by.items()}
    avg = sum(shares.values()) / len(shares) if shares else None
    counts = [sum(row[k] for row in cases) for k in range(2, 6)]
    state = "thin" if len(by) < 5 else "above" if avg > Fraction(1, 2) else "at_or_below"
    print(label, len(cases), len(by), *counts, f"{float(avg):.12f}" if shares else "NA", state)
    if detail:
        print("  country leads/windows", *(f"{k}={sum(v)}/{len(v)}" for k, v in by.items()))
        print("  code:start lead/rose/full/total", *(f"{c}:{t}=" + "".join(str(int(a)) for a in outcomes)
                                                      for c, t, *outcomes in cases))
    return set(by), state


def main(path):
    ledger = list(rebuild(path))
    print("2015 constant PPP dollars per resident (oecd) or nationally (national). Direct payments to institutions.")
    print("g government, h household. First payer defines cut. P primary, S combined secondary, T tertiary.")
    print("The roster recovered from original accounts equals the archived set.")
    print("Endpoints, changes, growth, rounding and accounting flags checked.")
    for name, i in (("matched", None), ("strict_three", 3), ("complete_three", 4)):
        dates = [(r[1], r[2]) for r in ledger if r[0] == "oecd" and (i is None or r[i])]
        print(name, "windows", len(dates), "systems", len({c for c, _ in dates}),
              "start years", sorted(Counter(t for _, t in dates).items()))
    print("First payer determines eligibility. It is not known who moved first.")
    print("A lead can accompany a fall. Full compares dollar amounts. Total uses reported all sources.")
    print("Household payments can be grant-financed. The denominator counts residents, not payers.")
    print("Sample, cut payer, compared levels, cut level, windows, systems, leads, rises, full replacements, total rises, equal-system lead share, verdict")
    for check in ("oecd", "national", "earliest", "strict_three", "complete_three", "rounding", "cut5"):
        unit = "national" if check == "national" else "oecd"
        for (p, q), (first, second) in product(PAIRS, (("g", "h"), ("h", "g"))):
            label = f"{check} {first} {'PST'[p]}{'PST'[q]}"
            combos, selections = Counter(), {p: [], q: []}
            for source, code, t, strict, complete, levels in ledger:
                if source != unit or (check == "strict_three" and not strict) or (check == "complete_three" and not complete):
                    continue
                if check == "rounding" and any(levels[j][k][2] for j in (p, q) for k in "gh"):
                    continue
                signs = "".join(sign(levels[j][first][0]) for j in (p, q))
                combos[signs] += 1
                if signs not in ("+-", "-+"):
                    continue
                j, k = (p, q) if signs == "-+" else (q, p)
                cut, other = levels[j], levels[k]
                if check == "cut5" and cut[first][1] > -5:
                    continue
                if check == "earliest" and any(s[0] == code for s in selections[j]):
                    continue
                lead = cut[second][1] - other[second][1] > GAP
                rose = cut[second][0] > 0
                selections[j].append((code, t, lead, rose, rose and cut["full"], cut["z"][0] > 0))
            if check in ("oecd", "national"):
                assert sum(combos.values()) == 73
                print("Signs", label, *(a+b+"="+str(combos[a+b]) for a, b in product("+-0", repeat=2)))
            a, b = [report(label + " cut_" + "PST"[j], selections[j], check == "oecd") for j in (p, q)]
            print("Both", label, len(a[0] & b[0]), sorted(a[0] & b[0]), "alignment", a[1] == b[1] == "above")


if __name__ == "__main__":
    main(Path(sys.argv[1]))
