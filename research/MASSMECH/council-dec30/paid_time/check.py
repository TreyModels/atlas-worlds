"""Independent check of OECD PISA 2012 Table IV.3.28. Run with the .xls file as argument."""
import hashlib
import math
import sys
from collections import Counter
from itertools import product
from pathlib import Path
from statistics import NormalDist, median

import xlrd

DIGEST = "905e0de4cc1a4de86b9057977886de2eade64db5a2b9f1a05e7a28e7c192dfe4"
RANGES = {"OECD": range(16, 50), "Partners": range(52, 83)}
LABELS = ("C", "H", "T", "cross", "hours")
SLOTS = sum(map(len, RANGES.values())) * 6
Z = {"raw": 0.0, "marginal": 1.96, "simultaneous": NormalDist().inv_cdf(1 - 0.05 / (2 * SLOTS))}


def extract(path):
    buf = Path(path).read_bytes()
    if hashlib.sha256(buf).hexdigest() != DIGEST:
        raise ValueError("Unexpected workbook version")
    sheet = xlrd.open_workbook(file_contents=buf, on_demand=True).sheet_by_name("Table IV.3.28 (web)")
    print(sheet.name, DIGEST)
    columns = []
    for phrase, letter in (("commercial company", "CH"), ("set by teachers (hours)", "B"), ("personal tutor", "BF")):
        start, = [i for i, v in enumerate(sheet.row_values(11)) if phrase in str(v)]
        assert xlrd.colname(start) == letter
        for q, title in enumerate(["Bottom", "Second", "Third", "Top"]):
            c = start + 2 * q
            assert sheet.cell_value(12, c) == title + " quarter of ESCS"
            assert sheet.row_values(13, c, c + 2) == ["Mean", "S.E."]
            columns.extend([c, c + 1])
    rows = []
    for group, numbers in RANGES.items():
        assert sheet.cell_value(numbers.start - 2, 0) == group
        for number in numbers:
            name = sheet.cell_value(number - 1, 0)
            cells = [sheet.cell(number - 1, c) for c in columns]
            invalid = []
            for i, x in enumerate(cells):
                if (x.ctype != xlrd.XL_CELL_NUMBER or not math.isfinite(x.value)
                        or not (x.value > 0 if i % 2 else 0 <= x.value <= 168)):
                    invalid.append(f"{xlrd.colname(columns[i])}{number}={x.value!r}")
            if invalid:
                print("Excluded", number, group, name, *invalid)
                continue
            # All four quarters were checked. Retain bottom and top in C, H, T order.
            means = [(cells[k].value, cells[k + 1].value) for k in (0, 6, 8, 14, 16, 22)]
            rows.append((number, group, name, means))
    if len(rows) < 30:
        raise ValueError("Fewer than 30 eligible systems")
    assert len({x[2] for x in rows}) == len(rows)
    return rows


def differences(c0, c1, h0, h1, t0, t1):
    return c1 - c0, h1 - h0, t1 - t0, c1 * h0 - c0 * h1, (c1 - c0) - (h1 - h0)


def rectangle(means, z):
    # Each contrast is affine in any one coordinate with all others held fixed.
    bounds = [(max(0.0, m - z * e), min(168.0, m + z * e)) for m, e in means]
    values = [differences(*args) for args in product(*bounds)]
    assert len(values) == 64
    return tuple((min(v), max(v)) for v in zip(*values))


def sign(bounds):
    lo, hi = bounds
    return "+" if lo > 0 else "-" if hi < 0 else "0" if lo == hi == 0 else "?"


def code(bounds):
    return "".join(map(sign, bounds))


def main(path):
    rows = extract(path)
    print("Original systems", SLOTS // 6, "eligible", len(rows), "Bonferroni slots", SLOTS)
    print("Marginal multipliers", Z)
    print("Signs in order", *LABELS, "(0 exact zero, ? includes zero)")
    print("Cross uses (hours/week)^2. The other contrasts use hours/week.")
    boxes = {r: {setting: rectangle(data, z) for setting, z in Z.items()}
             for r, _, _, data in rows}
    exact95 = NormalDist().inv_cdf(0.975)
    print("Sign differences using exact 97.5th percentile instead of 1.96",
          [name for r, _, name, data in rows if code(rectangle(data, exact95)) != code(boxes[r]["marginal"])])
    print("Group N contrast median raw(+,-,0) marginal(+,-,?) simultaneous(+,-,?) compatible_positive_min_max")
    for group in ("All", *RANGES):
        selected = [boxes[r] for r, g, _, _ in rows if group == "All" or group == g]
        for j, label in enumerate(LABELS):
            counts = []
            for setting in Z:
                signs = Counter(sign(x[setting][j]) for x in selected)
                assert sum(signs.values()) == len(selected)
                counts.append((signs["+"], signs["-"], signs["?"] + signs["0"]))
            point = [x["raw"][j][0] for x in selected]
            upper = sum(x["simultaneous"][j][1] > 0 for x in selected)
            print(group, len(point), label, format(median(point), ".12g"), *counts, (counts[-1][0], upper))
    opposite = [r for r, _, _, _ in rows if boxes[r]["raw"][3][0] * boxes[r]["raw"][4][0] < 0]
    print("Opposing raw cross and hours signs", len(opposite))
    for r, group, name, _ in rows:
        p = boxes[r]["raw"]
        if r in opposite:
            print(r, group, name, sign(p[3]), sign(p[4]))
    print("Worksheet row, raw, marginal, simultaneous, reporting system")
    for r, _, name, data in rows:
        rb = boxes[r]
        for raw, marginal, simultaneous in zip(rb["raw"], rb["marginal"], rb["simultaneous"]):
            assert simultaneous[0] <= marginal[0] <= raw[0] == raw[1] <= marginal[1] <= simultaneous[1]
        print(r, *(code(rb[key]) for key in Z), name)
    print("See OECD Volume IV territorial notes on Israel and Cyprus and sheet rows 86–87.")


if __name__ == "__main__":
    main(sys.argv[1])
