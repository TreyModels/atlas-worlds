"""Exact six-intervention coalitions for the three published F13 family splits."""

from pathlib import Path
import sys, math, itertools, json, os
from concurrent.futures import ProcessPoolExecutor
import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parent
FROZEN = ROOT / "frozen/guangzhou-final"
sys.path.insert(0, str(FROZEN))
from final_common import main_setting, gz_v5

names = ["home", "zone", "tutoring", "boarding", "routes", "kindergarten"]
off = [
    {"HOME": 0},
    {"TEACH_ZONE": 0},
    {"PRE_EFF": 0, "POST_EFF": 0},
    {"BOARD_SHARE": 0},
    {"ART_BONUS": 0, "HK_BONUS": 0},
    {"KG_EFF": 0, "KG_ACC_GAP": 0},
]
splits = pd.read_csv(FROZEN / "splits.csv")
every = splits[splits.split != "original"].groupby("draw").passed.all()
ids = every[every].index.tolist()
ref = splits[splits.board == 0.846].set_index(["draw", "split"])
assert len(ids) == 264


def top(d):
    return d["tal"] >= np.quantile(d["tal"], 0.9)


def scored(acad, score, fraction):
    eligible = np.where(acad, score, -np.inf)
    k = int(fraction * len(eligible))
    return acad & (eligible >= np.partition(eligible, -k)[-k])


def gap(u, group, poor, rich):
    return 100 * (u[group & rich].mean() - u[group & poor].mean())


def one(draw):
    outdir = ROOT / "split_settings"
    outdir.mkdir(exist_ok=True)
    path = outdir / f"{draw}.json"
    if path.exists():
        return
    seed, kw = main_setting(draw)
    baseline = gz_v5.run(n=40000, seed=seed, **kw)
    old = top(baseline)
    l, w = baseline["hukou"], baseline["logw"]
    low, high = np.quantile(w[l], [0.4, 0.6])
    poor = l & (w <= low)
    rich = l & (w >= high)
    assert (
        abs(gap(baseline["uni"], old, poor, rich) - ref.loc[(draw, "original"), "gap"])
        < 1e-9
    )
    results = []
    for label, rho in [("A", 0.0), ("D", 0.15), ("G", 0.30)]:
        p = dict(kw, TAL_WEALTH=rho, HOME=0.30 - rho, BOARD_SHARE=0.846)
        values = np.empty((64, 2))
        for mask in range(64):
            if mask & 16:
                continue
            if label == "G" and mask & 1:
                values[mask] = values[mask ^ 1]
                values[mask | 16] = values[(mask ^ 1) | 16]
                continue
            mod = p.copy()
            for bit, change in enumerate(off):
                if mask & (1 << bit):
                    mod.update(change)
            d = gz_v5.run(n=40000, seed=seed, **mod)
            if mask == 0:
                new = top(d)
            raw = scored(d["acad"], d["gk"], 0.10)
            for m, u in ((mask, d["uni"]), (mask | 16, raw)):
                values[m] = [gap(u, group, poor, rich) for group in (new, old)]
        assert (
            np.max(
                abs(
                    values[0]
                    - ref.loc[(draw, label), ["gap", "fixed"]].astype(float).values
                )
            )
            < 1e-9
        )
        for group, col in [("reclassified", 0), ("original", 1)]:
            v = values[:, col]
            phi = {}
            for bit, name in enumerate(names):
                phi[name] = sum(
                    (v[m] - v[m | (1 << bit)]) / (6 * math.comb(5, m.bit_count()))
                    for m in range(64)
                    if not m & (1 << bit)
                )
            assert abs(sum(phi.values()) - (v[0] - v[63])) < 1e-9
            results.append(
                dict(draw=draw, split=label, group=group, on=v[0], off=v[63], **phi)
            )
    tmp = path.with_suffix(".part")
    tmp.write_text(json.dumps(results))
    tmp.replace(path)


if __name__ == "__main__":
    workers = int(sys.argv[1]) if len(sys.argv) > 1 else 4
    with ProcessPoolExecutor(workers) as pool:
        for n, _ in enumerate(pool.map(one, ids), 1):
            if n % 25 == 0 or n == 264:
                print(n, flush=True)
    rows = [
        row
        for i in ids
        for row in json.loads((ROOT / "split_settings" / f"{i}.json").read_text())
    ]
    pd.DataFrame(rows).to_csv(ROOT / "split_attribution.csv", index=False)
