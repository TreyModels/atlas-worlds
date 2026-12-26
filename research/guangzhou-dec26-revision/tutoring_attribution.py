"""Exact tutoring contribution under three senior gain rules; unchanged coalitions reuse archived results."""

from comparisons import ROOT, main_setting, model, scored, masks, fixed_senior
from split_attribution import off, gap
from concurrent.futures import ProcessPoolExecutor
import math, json, sys
import numpy as np
import pandas as pd

archive = pd.read_csv(ROOT / "coalition_reference.csv").set_index("draw")


def calc(draw):
    outdir = ROOT / "tutor_settings"
    outdir.mkdir(exist_ok=True)
    path = outdir / f"{draw}.json"
    if path.exists():
        return
    seed, p = main_setting(draw)
    r = archive.loc[draw]
    terms = {label: 0.0 for label in ["stronger", "equal", "weaker"]}
    errors = []
    for m in range(64):
        if m & (4 | 16):
            continue
        change = p.copy()
        for b, kwargs in enumerate(off):
            if m & (1 << b):
                change.update(kwargs)
        d = model.run(n=40000, seed=seed, **change)
        g = masks(d)
        for label, sign in [("stronger", 1), ("equal", 0), ("weaker", -1)]:
            v = fixed_senior(d, sign) if sign != 1 else d
            for mask, u in [(m, v["uni"]), (m | 16, scored(v["acad"], v["gk"], 0.1))]:
                outcome = 100 * (u[g["rich40"]].mean() - u[g["poor40"]].mean())
                if sign == 1:
                    errors.append(abs(outcome - r[f"c{mask}_gap"]))
                terms[label] += (outcome - r[f"c{mask | 4}_gap"]) / (
                    6 * math.comb(5, mask.bit_count())
                )
                if mask == 0:
                    terms[label + "_contrast"] = outcome - r["c63_gap"]
    assert (
        max(errors) < 1e-9 and abs(terms["stronger"] - r["shapley_tutoring_gap"]) < 1e-9
    )
    tmp = path.with_suffix(".part")
    tmp.write_text(json.dumps(dict(draw=draw, **terms)))
    tmp.replace(path)


if __name__ == "__main__":
    with ProcessPoolExecutor(int(sys.argv[1])) as pool:
        for n, _ in enumerate(pool.map(calc, archive.index), 1):
            if n % 50 == 0:
                print(n, flush=True)
    pd.DataFrame(
        [
            json.loads((ROOT / "tutor_settings" / f"{i}.json").read_text())
            for i in archive.index
        ]
    ).to_csv(ROOT / "tutoring_attribution.csv", index=False)
