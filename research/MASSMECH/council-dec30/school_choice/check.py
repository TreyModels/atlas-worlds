"""Reproduce the frozen PA006 comparison from OECD's public chapter 6 workbook.

Run python3 -B check.py /path/to/qa7j9x.xlsx > check.txt
Requires openpyxl. No other local input or network access.
"""
import argparse
from collections import Counter
from hashlib import sha256
from math import isclose, isfinite
import os
from pathlib import Path
from statistics import NormalDist

for name in ("OPENBLAS_NUM_THREADS", "OMP_NUM_THREADS", "MKL_NUM_THREADS",
             "VECLIB_MAXIMUM_THREADS", "BLIS_NUM_THREADS", "NUMEXPR_NUM_THREADS"):
    os.environ[name] = "1"

from openpyxl import load_workbook

DIGEST = "a664b8c06cec44722b01426da97a11dbcbfe817056faec1ce0872597462d7b84"
SHEET = "Table II.B1.6.25"
# Each starting column is followed by the SE and then the coverage symbol.
ITEMS = {"R": 5, "C": 20, "A": 29}
NORMAL = NormalDist()


def numeric(x):
    return isinstance(x, (int, float)) and isfinite(x)


def usable(triple):
    value, se, _ = triple
    return numeric(value) and numeric(se) and se > 0


def read(path):
    if sha256(path.read_bytes()).hexdigest() != DIGEST:
        raise ValueError("Unexpected OECD chapter 6 workbook")
    wb = load_workbook(path, read_only=True, data_only=True)
    try:
        rows = dict(enumerate(wb[SHEET].iter_rows(
            min_row=7, max_row=93, max_col=31, values_only=True), 7))
    finally:
        wb.close()
    assert rows[10][0] == "OECD" and rows[49][0] == "Partners"
    assert rows[48][0] == "OECD average"
    assert "advantaged and disadvantaged" in rows[7][1]
    for key, keyword in zip(ITEMS, ("good reputation", "Expenses are low",
                                    "academic achievement")):
        col = ITEMS[key] - 1
        assert keyword in rows[8][col]
        assert rows[9][col:col+2] == ("% dif.", "S.E.")
    # Validate the orientation against the OECD narrative before classification.
    avg = [rows[48][col - 1] for col in ITEMS.values()]
    assert avg[0] > 0 and avg[1] < 0 and avg[2] > 0
    print("PISA 2022 |", SHEET, "|", DIGEST)
    print("R reputation, C low expenses, A high academic achievement")
    print("Advantaged minus disadvantaged in percentage points")
    print("OECD average for orientation only (R C A):",
          *(f"{x:.6f}" for x in avg))
    records = []
    for i in (*range(11, 48), *range(50, 94)):
        obs = rows[i]
        record = {"row": i, "name": obs[0],
                  "block": "OECD" if i < 48 else "partner"}
        for key, col in ITEMS.items():
            record[key] = obs[col-1:col+2]
        records.append(record)
    assert len({r["name"] for r in records}) == len(records) == 81
    return records


def sign(x):
    return "+" if x > 0 else "-" if x < 0 else "0"


def clear(interval):
    if interval is None:
        return "NA"
    low, high = interval
    return "+" if low > 0 else "-" if high < 0 else "?"


def interval(triple, z):
    if not usable(triple):
        return None
    estimate, se, _ = triple
    return estimate - z * se, estimate + z * se


def subtract(a, b):
    if a is None or b is None:
        return None
    return a[0] - b[1], a[1] - b[0]


def measure(r, z, keys):
    bands = {item: interval(r[item], z) for item in keys}
    for key in keys[1:]:
        bands["R-" + key] = subtract(bands["R"], bands[key])
        if bands["R-" + key] is not None:
            # Check endpoint subtraction against the sum of both half-widths.
            x, sx, _ = r["R"]
            y, sy, _ = r[key]
            lo, hi = bands["R-" + key]
            assert isclose(lo, x-y-z*(sx+sy), abs_tol=1e-12)
            assert isclose(hi, x-y+z*(sx+sy), abs_tol=1e-12)
    return bands


def clean(r, keys):
    return ("*" not in r["name"] and
            all(usable(r[k]) and not r[k][2] for k in keys))


def describe(tag, rows, bands):
    pair = Counter()
    raw = Counter()
    counts = {}
    for r in rows:
        b = bands[r["row"]]
        raw[sign(r["R"][0]) + sign(r["C"][0])] += 1
        joint = clear(b["R"]) + clear(b["C"])
        pair["?" if "?" in joint else joint] += 1
        for item, limits in b.items():
            counts.setdefault(item, Counter())[clear(limits)] += 1
    patterns = ["+-", "-+", "++", "--"]
    print(tag, "n", len(rows),
          "| point [+- -+ ++ -- ties]", *(raw[p] for p in patterns),
          sum(raw[p] for p in raw if "0" in p),
          "| both clear [+- -+ ++ --] unresolved",
          *(pair[p] for p in patterns), pair["?"])
    print("  count order [+ - ? NA]",
          " ".join(item + "=" + "/".join(str(counter[s]) for s in
                   ("+", "-", "?", "NA")) for item, counter in counts.items()))


def show(band):
    if band is None:
        return "NA"
    return f"{clear(band)}[{band[0]:.5f},{band[1]:.5f}]"


def main(path):
    records = read(path)
    data = [r for r in records if usable(r["R"]) and usable(r["C"])]
    assert len(data) == 16
    print("Coverage symbols: blank >=75%, † 50% to <75%, ‡ <50%, * sampling warning")
    print("Frame and inputs. Each item shows estimate / SE / symbol. Dots denote blank fields.")
    for r in records:
        parts = []
        for key in ITEMS:
            parts.append(key+"="+"/".join(
                "." if x in ("", None) else f"{x:.7f}" if numeric(x) else str(x)
                for x in r[key]))
        print(r["row"], r["block"], r["name"], *parts)
    for slots, keys in ((1, "RC"), (2*len(data), "RC"), (3*len(data), "RCA")):
        z = -NORMAL.inv_cdf(.025/slots)
        assert isclose(2*NORMAL.cdf(-z)*slots, .05, abs_tol=1e-12)
        bands = {r["row"]: measure(r, z, keys) for r in data}
        print(f"\n{keys} | {'pointwise' if slots==1 else 'Bonferroni'}"
              f" | slots={slots} | z={z:.12f}")
        for tag, subset in (("all", data), ("unflagged", [r for r in data if clean(r, keys)])):
            describe(tag, subset, bands)
            for block in ("OECD", "partner"):
                describe(tag+" "+block, [r for r in subset if r["block"] == block], bands)
        selected = [r["name"] for r in data if clear(bands[r["row"]]["R"]) == "+"
                    and clear(bands[r["row"]]["C"]) == "-"]
        print("Both clear in predicted directions:", ", ".join(selected) or "none")
        print("Rows with included items, marginal intervals and endpoint differences")
        for r in data:
            print(r["row"], r["name"], "unflagged" if clean(r, keys) else "flagged",
                  *(k+"="+show(v) for k,v in bands[r["row"]].items()))
    print("\n? includes zero. Differences use interval endpoints without a covariance assumption.")
    print("Each item was rated separately. These responses cannot identify a trade-off in enrolment.")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("workbook", type=Path)
    main(parser.parse_args().workbook)
