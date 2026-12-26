"""Change the two cash-income inputs on the frozen cohorts. Reuse all saved baseline results."""
import argparse
from concurrent.futures import ProcessPoolExecutor
from functools import partial
from pathlib import Path
import sys

import numpy as np
import pandas as pd
from scipy.special import ndtri

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
sys.path.insert(0, str(ROOT))
from comparisons import masks, outcomes, model, price, main_setting

saved = pd.read_csv(ROOT / "paired_runs.csv").set_index(["draw", "arm"])
draws = pd.read_csv(ROOT / "draws.csv").set_index("draw")
splits = pd.read_csv(ROOT / "frozen/guangzhou-final/splits.csv")
common = splits[splits.split != "original"].groupby("draw").passed.all()
split_ref = splits[splits.board == .846].set_index(["draw", "split"])
dest = pd.read_csv(HERE / "resident_deciles.csv")
INCOMES = {}
for family in ("lognormal", "gamma"):
    t = dest[(dest.family == family) & (dest.weight_rule == "headcounts")].set_index("decile")
    cuts = t.upper_cut_yuan
    # Preserve the historical household-size proxy. Match the median and 90:10 ratio
    # with the lognormal mapping already implemented in the pupil model.
    INCOMES[family] = dict(MED_INCOME=2.22 * cuts[5],
                           INC_SIGMA=np.log(cuts[9]/cuts[1]) / (2*ndtri(.9)))
METRICS = [f"{tier}_{group}" for tier in ("top10", "top20") for group in
           ("poor10", "poor40", "rich40", "rich20", "rich10")] + ["gap", "acad_able_migrants"]


def run_setting(draw, size_stress=False):
    seed, kw = main_setting(draw)
    result = []
    rows = {"baseline": {}, "combined": {}}
    for route in rows:
        for name in METRICS:
            rows[route][name] = saved.loc[(draw, route), name]
    original = None
    scenarios = INCOMES
    if size_stress:
        # The 2021 urban household survey averaged 3.20 residents. Test this
        # alternative multiplier without claiming it measures candidates’ households.
        inputs = dict(INCOMES["lognormal"])
        inputs["MED_INCOME"] *= 3.20 / 2.22
        scenarios = {"size_3.20_lognormal": inputs}
    for family, inputs in scenarios.items():
        def run(**more):
            return model.run(n=40000, seed=seed, **{**kw, **inputs, **more})
        baseline = run()
        groups = masks(baseline)
        if original is None:
            original = groups
        assert all(np.array_equal(groups[g], original[g]) for g in groups)
        combined = run(migrant_arm=True, public_junior=.46, senior_eligible=29451/31652,
                       fee_offers=price)
        assert np.array_equal(baseline["tal"], combined["tal"])
        for route, data in (("baseline", baseline), ("combined", combined)):
            values = outcomes(data, groups)
            for name in METRICS:
                result.append((draw, family, route, name, rows[route][name], values[name]))
        if not size_stress and common.get(draw, False):
            for split, rho in (("A", 0.), ("G", .30)):
                data = run(BOARD_SHARE=.846, TAL_WEALTH=rho, HOME=.30-rho)
                g = masks(data)
                within = 100 * (data["uni"][g["rich40"]].mean() - data["uni"][g["poor40"]].mean())
                fixed = 100 * (data["uni"][groups["rich40"]].mean() - data["uni"][groups["poor40"]].mean())
                old = split_ref.loc[(draw, split)]
                for name, oldval, newval in (("gap_new_top", old.gap, within), ("gap_original_top", old.fixed, fixed)):
                    result.append((draw, family, "starting_rank_"+split, name, oldval, newval))
    return result


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--workers", type=int, default=4)
    ap.add_argument("--size-stress", action="store_true")
    args = ap.parse_args()
    prefix = "size_stress" if args.size_stress else "placement"
    ids = sorted(saved.xs("baseline", level="arm").index)
    assert len(ids) == 342 and common.sum() == 264
    # Check that baseline and experimental code agree with the saved levels for one complete cohort.
    seed, kw = main_setting(ids[0])
    base = model.run(n=40000, seed=seed, **kw)
    values = outcomes(base, masks(base))
    for name in METRICS:
        np.testing.assert_allclose(values[name], saved.loc[(ids[0],"baseline"), name], atol=1e-9)
    with ProcessPoolExecutor(args.workers) as pool:
        chunks = list(pool.map(partial(run_setting, size_stress=args.size_stress), ids, chunksize=4))
    frame = pd.DataFrame([r for chunk in chunks for r in chunk],
                         columns=["draw", "family", "route", "metric", "original", "updated"])
    frame["change_pp"] = frame.updated - frame.original
    frame.to_csv(HERE / f"{prefix}_pairs.csv", index=False, float_format="%.9f")
    summary = []
    for screen, subset in (("Guangzhou", frame), ("Anhui", frame[frame.draw.isin(draws[draws.rev26_R2zk.between(.08,.10)].index)])):
        for key, rows in subset.groupby(["family", "route", "metric"]):
            if screen=="Anhui" and key[1].startswith("starting_rank"):
                continue
            summary.append([screen,*key,len(rows),rows.original.median(),rows.updated.median(),
                            *np.quantile(rows.change_pp,[.5,.05,.95])])
    pd.DataFrame(summary, columns=["screen","family","route","metric","n","original","updated",
                 "paired_median_pp","paired_p05_pp","paired_p95_pp"]).to_csv(
                     HERE / f"{prefix}_summary.csv", index=False, float_format="%.6f")
    print(f"Saved {len(frame)} paired results to {prefix}_pairs.csv")


if __name__ == "__main__":
    main()
