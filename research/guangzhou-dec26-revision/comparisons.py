"""Paired changes in seat access and tutoring, preserving the original 342 settings."""

from pathlib import Path
import sys, math, json
import numpy as np
import pandas as pd
from concurrent.futures import ProcessPoolExecutor
from split_attribution import ROOT, FROZEN, main_setting, scored, top
import experimental_model as model

ref = pd.read_csv(FROZEN / "reference.csv").set_index("draw")
fees = pd.read_csv(ROOT / "ordinary_fees.csv")
price = (fees.annual_charge.to_numpy(), fees.seats.to_numpy())


def masks(d):
    able = top(d)
    l = d["hukou"]
    w = d["logw"]
    q = np.quantile(w[l], [0.1, 0.4, 0.6, 0.8, 0.9])
    return dict(
        poor10=able & l & (w <= q[0]),
        poor40=able & l & (w <= q[1]),
        rich40=able & l & (w >= q[2]),
        rich20=able & l & (w >= q[3]),
        rich10=able & l & (w >= q[4]),
        local=able & l,
        migrant=able & ~l,
    )


def outcomes(d, g):
    ten = d["uni"]
    twenty = scored(d["acad"], d["gk_eff"], 0.2)
    r = {
        f"{key}_{k}": 100 * u[m].mean()
        for k, m in g.items()
        for key, u in [("top10", ten), ("top20", twenty)]
    }
    r["gap"] = r["top10_rich40"] - r["top10_poor40"]
    for k, mask in [
        ("migrants", ~d["hukou"]),
        ("locals", d["hukou"]),
        ("able_migrants", g["migrant"]),
        ("able_locals", g["local"]),
    ]:
        for event in ["public", "private", "acad", "exitp"]:
            r[f"{event}_{k}"] = 100 * d[event][mask].mean()
    return r


def standardized_senior_gain(d):
    rec = d["acad"] & (d["term"] | d["hol"])
    return d["post_gain"][rec].mean() / d["sd_gk0"]


def report_reg(d):
    a = d["acad"]
    D = (d["term"] | d["hol"])[a]
    X = np.column_stack((np.ones(a.sum()), D, d["logw"][a], d["zk"][a] / d["sd_zk0"]))
    beta = np.linalg.lstsq(X, d["gk"][a] / d["sd_gk0"], rcond=None)[0][1]
    return dict(
        beta=beta,
        gain=standardized_senior_gain(d),
        pre_gain=d["pre_term"][d["pre"]].mean() / d["sd_zk0"],
        pre_n=d["pre"].sum(),
        post_n=D.sum(),
    )


def fixed_senior(d, sign):
    # Change the assigned payoff after senior-high purchasing. Reuse all individuals and route decisions.
    a = d["acad"]
    recipient = a & (d["term"] | d["hol"])
    t = d["tal"]
    rank = (np.argsort(np.argsort(t)) + 0.5) / len(t)
    exposure = d["term"].astype(float) + d["hol"]
    shape = exposure * (1 + sign * d["p"]["TUT_TAL_SLOPE"] * (2 * rank - 1))
    gain = shape * (d["post_gain"][recipient].mean() / shape[recipient].mean())
    diff = gain - d["post_gain"]
    v = dict(d, post_gain=gain, gk=d["gk"] + diff, gk_eff=d["gk_eff"] + diff)
    v["uni"] = scored(a, v["gk_eff"], 0.1)
    return v


def calc(draw):
    outdir = ROOT / "comp_settings"
    outdir.mkdir(exist_ok=True)
    path = outdir / f"{draw}.json"
    if path.exists():
        return
    seed, kw = main_setting(draw)

    def run(**mods):
        return model.run(n=40000, seed=seed, **{**kw, **mods})

    base = run()
    g = masks(base)
    table = outcomes(base, g)
    base_reg = report_reg(base)
    assert abs(table["top10_poor40"] / 100 - ref.loc[draw, "base_poor40"]) < 1e-12
    assert abs(base_reg["beta"] - ref.loc[draw, "naive_est_i"]) < 1e-10
    assert abs(base_reg["gain"] - ref.loc[draw, "naive_true_post"]) < 1e-10
    rows = [dict(draw=draw, arm="baseline", **table, **base_reg)]
    defaults = dict(
        migrant_arm=True,
        public_junior=0.46,
        senior_eligible=29451 / 31652,
        fee_offers=price,
    )
    arms = {
        "school_only": dict(public_junior=0.46, senior_eligible=1, fee_offers=None),
        "eligible_only": dict(public_junior=0, fee_offers=None),
        "fees_only": dict(public_junior=0, senior_eligible=1),
        "combined": {},
        "public30": dict(public_junior=0.30),
        "public70": dict(public_junior=0.70),
        "no_private_penalty": dict(MINBAN_PEN=0),
        "afford30": dict(AFFORD=0.30),
        "afford50": dict(AFFORD=0.50),
    }
    for arm, over in arms.items():
        d = run(**{**defaults, **over})
        assert not np.any(d["public"] & d["private"])
        assert np.array_equal(d["tal"], base["tal"])
        assert d["public"].sum() == base["public"].sum()
        rows.append(dict(draw=draw, arm=arm, **outcomes(d, g)))
    for label, sign in [("stronger", 1), ("equal", 0), ("weaker", -1)]:
        d = fixed_senior(base, sign)
        if sign == 1:
            assert np.array_equal(base["uni"], d["uni"])
        rr = report_reg(d)
        assert abs(rr["gain"] - base_reg["gain"]) < 1e-11
        rows.append(
            dict(draw=draw, arm="fixed_senior_" + label, **outcomes(d, g), **rr)
        )
        for rule, prior in [("wealth", 0), ("remedial", -0.5)]:
            v = run(
                PRE_PERF=prior,
                PRIOR_INDEP=True,
                TUT_TAL_SLOPE=sign * base["p"]["TUT_TAL_SLOPE"],
                pre_mean=base_reg["pre_gain"],
                post_mean=base_reg["gain"],
            )
            if sign == 1 and prior == 0:
                assert np.array_equal(base["uni"], v["uni"])
            rr = report_reg(v)
            assert (
                abs(rr["gain"] - base_reg["gain"]) < 1e-11
                and abs(rr["pre_gain"] - base_reg["pre_gain"]) < 1e-11
            )
            rows.append(dict(draw=draw, arm=rule + "_" + label, **outcomes(v, g), **rr))
    tmp = path.with_suffix(".part")
    tmp.write_text(json.dumps(rows, default=lambda n: n.item()))
    tmp.replace(path)


if __name__ == "__main__":
    ids = ref.index.tolist()
    if len(sys.argv) > 2:
        ids = ids[: int(sys.argv[2])]
    with ProcessPoolExecutor(int(sys.argv[1])) as pool:
        for n, _ in enumerate(pool.map(calc, ids), 1):
            if n % 40 == 0:
                print(n, flush=True)
    if len(ids) == 342:
        pd.DataFrame(
            [
                r
                for i in ids
                for r in json.loads((ROOT / "comp_settings" / f"{i}.json").read_text())
            ]
        ).to_csv(ROOT / "paired_runs.csv", index=False)
