"""Replay the published population/income stage only, using saved setting IDs and seeds."""
import csv
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
sys.path.insert(0, str(ROOT / "frozen" / "guangzhou-final"))
from final_common import N_PUPILS, gz_v5, main_setting

PROB = np.arange(1, 10) / 10


def population(seed, p):
    rng = np.random.default_rng(np.random.SeedSequence(seed).spawn(8)[0])
    zones = rng.normal(size=p["N_JUNIOR"])
    school = rng.integers(0, p["N_JUNIOR"], N_PUPILS)
    local = rng.random(N_PUPILS) >= p["NONHUKOU"]
    resources = (p["SEG"] * zones[school] + np.sqrt(1 - p["SEG"]**2) * rng.normal(size=N_PUPILS)
                 + p["NH_WEALTH"] * (~local))
    income = p["MED_INCOME"] * np.exp(p["INC_SIGMA"] * resources)
    return local, resources, income


def main():
    with (ROOT / "draws.csv").open() as stream:
        retained = {int(r["draw"]): r for r in csv.DictReader(stream)
                    if r["rev26_accepted4"] == "1" and float(r["local_demand"]) < .9}
    with (ROOT / "frozen/guangzhou-final/reference.csv").open() as stream:
        assert set(retained) == {int(r["draw"]) for r in csv.DictReader(stream)}
    assert len(retained) == 342
    cuts = {"local_hukou": [], "all_candidates": []}
    for draw, row in retained.items():
        seed, setting = main_setting(draw)
        assert seed == int(row["seed"])
        params = {**gz_v5.P, **setting}
        np.testing.assert_allclose(params["INC_SIGMA"], float(row["in_INC_SIGMA"]))
        assert params["MED_INCOME"] == 163000
        local, resources, income = population(seed, params)
        # The frozen model ranks these pupils by resources. Verify identical membership
        # under the cash mapping at each of the nine published-income boundaries.
        for group, mask in (("local_hukou", local), ("all_candidates", slice(None))):
            values, ranks = income[mask], resources[mask]
            cut = np.quantile(values, PROB)
            rank_cut = np.quantile(ranks, PROB)
            for threshold, rank in zip(cut, rank_cut):
                assert np.array_equal(values <= threshold, ranks <= rank)
            cuts[group].append(cut)
    with (HERE / "model_family_cutoffs.csv").open("w", newline="") as stream:
        writer = csv.writer(stream, lineterminator="\n")
        writer.writerow(["cohort", "percentile", "p05_setting_yuan", "median_setting_yuan", "p95_setting_yuan"])
        for group, matrix in cuts.items():
            for p, limits in zip(PROB, np.quantile(matrix, [.05,.5,.95], axis=0).T):
                writer.writerow([group, round(p*100), *np.round(limits, 2)])


if __name__ == "__main__":
    main()
