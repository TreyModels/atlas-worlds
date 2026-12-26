"""Reconstruct per-person Guangzhou income using published group averages.

Rebuild with numpy and scipy. All output amounts are nominal annual yuan.
"""
import csv
from pathlib import Path

import numpy as np
from scipy.optimize import brentq, minimize_scalar
from scipy.special import gammainc, gammaincinv, ndtr, ndtri

HERE = Path(__file__).resolve().parent
SECTORS = ("urban", "rural")
OBSERVED = {
    "urban": np.array([37849.50, 55472.76, 75947.16, 92787.27, 127548.05]),
    "rural": np.array([19329.42, 27488.29, 34779.46, 43452.47, 62751.17]),
}
PEOPLE = {"urban": [903, 820, 750, 718, 649], "rural": [413, 390, 358, 349, 311]}
PUBLISHED = {"urban": 74416.17, "rural": 34533.26}
PROJECTED = np.array([86069 * 1.044, 43145 * 1.058])
MIX = np.array([.8756, .1244])
DECILES = np.arange(1, 10) / 10


def write(name, rows):
    with (HERE / name).open("w", newline="") as stream:
        writer = csv.DictWriter(stream, fieldnames=rows[0], lineterminator="\n")
        writer.writeheader()
        writer.writerows(rows)


def masses(sector, rule):
    shares = np.array(PEOPLE[sector]) / sum(PEOPLE[sector])
    if rule == "headcounts":
        return shares
    # Minimum relative-entropy change to sample masses that matches the official mean.
    relative = OBSERVED[sector] / PUBLISHED[sector] - 1
    def imbalance(slope):
        return np.dot(shares * np.exp(slope * relative), relative)
    tilt = brentq(imbalance, -10, 10)
    calibrated = shares * np.exp(tilt * relative)
    return calibrated / calibrated.sum()


def lorenz(family, shape, cumulative):
    if family == "lognormal":
        return ndtr(ndtri(cumulative) - shape)
    return gammainc(shape + 1, gammaincinv(shape, cumulative))


def group_predictions(family, shape, weights, anchor):
    ends = np.r_[0., np.cumsum(weights)].clip(0, 1)
    ends[-1] = 1
    return anchor * np.diff(lorenz(family, shape, ends)) / weights


def fit(family, weights, anchor, observed, fit_bins):
    def objective(shape):
        fitted = group_predictions(family, shape, weights, anchor)
        return np.mean(np.log(fitted[fit_bins] / observed[fit_bins]) ** 2)
    bounds = (.05, 2.) if family == "lognormal" else (.2, 40.)
    return minimize_scalar(objective, bounds=bounds, method="bounded").x


def mix_table(family, shapes):
    def cumulative(amount, income=False):
        if amount == 0:
            return 0.
        if family == "lognormal":
            z = np.log(amount / PROJECTED) / shapes + shapes / 2
            parts = ndtr(z - shapes) if income else ndtr(z)
        else:
            parts = gammainc(shapes + int(income), shapes * amount / PROJECTED)
        return MIX @ (parts * PROJECTED if income else parts)
    cuts = np.array([brentq(lambda x: cumulative(x) - p, 1., 1e7) for p in DECILES])
    totals = np.r_[0., [cumulative(x, income=True) for x in cuts], MIX @ PROJECTED]
    means = np.diff(totals) * 10
    np.testing.assert_allclose(means.mean(), MIX @ PROJECTED)
    assert np.all(np.diff(means) > 0) and np.all(means[:-1] < cuts) and np.all(cuts < means[1:])
    return cuts, means


def legacy_shape(values):
    mids = ndtri(np.arange(.1, 1., .2))
    return np.polyfit(mids, np.log(values), 1)[0]


def reproduce():
    weights = np.array([3.43, 3.26, 3.16, 3.01, 2.94])
    weights /= weights.sum()
    urban = OBSERVED["urban"]
    old = np.array([14061.67, 26511.86, 37608.13, 45592.75, 67310.86])
    baseline = urban / (urban @ weights)
    drift = (baseline - old / old.mean()) / 9
    rows = []
    with (HERE / "archived_urban.csv").open() as stream:
        archived = list(csv.DictReader(stream))
    for source, factor in zip(archived, [0, .30, 1, -.30], strict=True):
        position = baseline + 5 * factor * drift
        groups = PROJECTED[0] * position / (weights @ position)
        shape = legacy_shape(groups)
        row = dict(scenario=source["scenario"])
        row.update({f"Q{i}": round(v) for i, v in enumerate(groups, 1)})
        row.update(mean=round(weights @ groups), hi_lo=round(groups[-1] / groups[0], 2),
                   top20_share=round(100 * weights[-1] * groups[-1] / PROJECTED[0], 1),
                   gini=round(2 * ndtr(shape / np.sqrt(2)) - 1, 3),
                   p90_p10=round(np.exp(2.5631 * shape), 1))
        assert all(float(row[k]) == float(source[k]) for k in source if k != "scenario")
        rows.append(row)
    write("urban_reproduction.csv", rows)
    shapes = np.array([legacy_shape(OBSERVED[s]) for s in SECTORS])
    cuts, means = mix_table("lognormal", shapes)
    rng = np.random.default_rng(7)
    n = 4_000_000
    nu = int(n * MIX[0])
    samples = [rng.lognormal(np.log(mu) - s*s/2, s, size) for mu, s, size in
               zip(PROJECTED, shapes, [nu, n - nu], strict=True)]
    ordered = np.sort(np.concatenate(samples))
    bad_indices = np.r_[0, np.percentile(ordered, [20, 40, 60, 80]).astype(int), n]
    bad = [ordered[i:j].mean() for i, j in zip(bad_indices[:-1], bad_indices[1:])]
    fixed = ordered.reshape(5, -1).mean(axis=1)
    exact = means.reshape(5, 2).mean(axis=1)
    np.testing.assert_allclose(fixed, exact, rtol=.002)
    memo = [34400, 56900, 75500, 99000, 155900]
    write("citywide_quintile_check.csv", [
        dict(quintile=i+1, archived_memo=memo[i], archived_indexing=round(bad[i]),
             corrected_same_draws=round(fixed[i]), analytic_same_model=round(exact[i]))
        for i in range(5)])
    return cuts, means


def check_next_year():
    # 2021 Guangzhou Statistical Yearbook, 2020 data. Only the 2020 five means
    # enter the fit. Supply the 2021 aggregate level and headcounts but none of
    # the five 2021 income means as inputs to the prediction.
    inputs = {
        "urban": (68304.10, [877, 769, 754, 663, 648],
                  [36040.49, 52754.27, 69870.14, 85483.35, 117161.91]),
        "rural": (31266.30, [410, 387, 355, 346, 307],
                  [17720.68, 24977.48, 31020.58, 39273.34, 55266.26]),
    }
    rows = []
    for sector, (mean, counts, grouped) in inputs.items():
        weights = np.asarray(counts) / sum(counts)
        for family in ("lognormal", "gamma"):
            shape = fit(family, weights, mean, np.asarray(grouped), slice(None))
            predicted = group_predictions(family, shape, masses(sector, "headcounts"), PUBLISHED[sector])
            for i, observed in enumerate(OBSERVED[sector]):
                rows.append(dict(family=family, sector=sector, group=i+1, mean_2020=grouped[i],
                                 fitted_shape_2020=round(shape, 7), predicted_2021=round(predicted[i], 2),
                                 observed_2021=observed, error_pct=round(100*(predicted[i]/observed-1), 3)))
    write("next_year_check.csv", rows)


def main():
    check_next_year()
    legacy_cuts, legacy_means = reproduce()
    deciles, fits, diagnostics = [], [], []
    def record(rule, family, cuts, means):
        for i, avg in enumerate(means):
            deciles.append(dict(weight_rule=rule, family=family, decile=i+1,
                                 upper_cut_yuan=round(cuts[i], 2) if i<9 else "",
                                 mean_yuan=round(avg, 2)))
    record("archived_midpoint", "lognormal", legacy_cuts, legacy_means)
    for rule in ("headcounts", "mean_matched"):
        for family in ("lognormal", "gamma"):
            shapes = []
            for sector in SECTORS:
                weights = masses(sector, rule)
                published = PUBLISHED[sector]
                observed = OBSERVED[sector]
                shape = fit(family, weights, published, observed, slice(None))
                shapes.append(shape)
                predicted = group_predictions(family, shape, weights, published)
                # Fix the independent published mean, fit the middle three, then score the two tails.
                core = fit(family, weights, published, observed, slice(1, 4))
                held = group_predictions(family, core, weights, published)
                for i, value in enumerate(observed):
                    fits.append(dict(rule=rule, family=family, sector=sector, group=i+1,
                                     population_share=round(weights[i], 7), source_mean=value,
                                     fitted=round(predicted[i], 2), middle_three_fit=round(held[i], 2)))
                totals = np.r_[0, np.cumsum(weights * observed)] / (weights @ observed)
                # Straight segments show inequality between groups only under these weights.
                grouped_gini = 1 - np.dot(weights, totals[:-1] + totals[1:])
                diagnostics.append(dict(rule=rule, family=family, sector=sector, shape=round(shape, 6),
                     published_mean=published, reconstructed_mean=round(weights @ observed, 2),
                     grouped_gini=round(grouped_gini, 5),
                     rms_relative_error_pct=round(100*np.sqrt(np.mean((predicted / observed - 1)**2)), 2),
                     holdout_low_error_pct=round(100*(held[0]/observed[0]-1), 2),
                     holdout_high_error_pct=round(100*(held[-1]/observed[-1]-1), 2)))
            record(rule, family, *mix_table(family, np.array(shapes)))
    write("resident_deciles.csv", deciles)
    write("group_fits.csv", fits)
    write("fit_diagnostics.csv", diagnostics)


if __name__ == "__main__":
    main()
