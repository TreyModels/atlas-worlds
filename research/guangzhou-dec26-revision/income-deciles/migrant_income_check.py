"""Compare reported family incomes with the published Guangzhou population model."""
import csv
from itertools import accumulate
from pathlib import Path

import numpy as np

from family_cutoffs import ROOT, gz_v5, main_setting, population


def reported_counts(percentages, n):
    """Recover bin counts within 0.01 percentage points of the published table."""
    counts = [round(pct * n / 100) for pct in percentages]
    assert sum(counts) == n
    # The printed 18.41% in the migrant-couple column implies 30/163 (18.405%).
    assert all(abs(100 * count / n - pct) <= .01 for count, pct in zip(counts, percentages))
    return counts


def band_comparisons(study, period, cutoffs, local, migrants):
    assert len(cutoffs) + 1 == len(local) == len(migrants)
    return [(study, period, cutoff, lc, sum(local), mc, sum(migrants))
            for cutoff, lc, mc in zip(cutoffs, accumulate(local), accumulate(migrants))]


def main():
    # Liu (2021), Figure 4. Parent questionnaire item 5 clarifies the lowest band.
    comparisons = band_comparisons(
        "Guangzhou two schools, 2017", "annual",
        [50000, 100000, 150000, 200000, 250000], [22, 29, 26, 17, 7, 9],
        [18, 59, 31, 15, 12, 17],
    )
    # Wen and Zhou (2022), Table 2. Adults with jobs, by co-resident family type.
    monthly_edges = [3000, 5000, 8000, 10000, 20000]
    comparisons += band_comparisons(
        "Guangzhou couples with children, 2013", "monthly", monthly_edges,
        reported_counts([0.91, 9.85, 29.38, 26.64, 22.45, 10.77], 548),
        reported_counts([3.68, 18.41, 37.42, 10.43, 19.02, 11.04], 163),
    )
    comparisons += band_comparisons(
        "Guangzhou three generations, 2013", "monthly", monthly_edges,
        reported_counts([1.60, 6.40, 22.40, 30.40, 28.80, 10.40], 125),
        reported_counts([0., 17.78, 22.22, 20., 31.11, 8.89], 45),
    )
    # Ke et al. (2020), Table 2. The lowest band includes its upper boundary.
    comparisons += band_comparisons(
        "Shenzhen Futian, 2018", "annual", [150000, 500000, 1000000],
        [60, 211, 67, 9], [63, 90, 6, 2],
    )

    with (ROOT / "frozen/guangzhou-final/reference.csv").open() as stream:
        draws = [int(row["draw"]) for row in csv.DictReader(stream)]
    assert len(set(draws)) == len(draws) == 342
    local_percentiles = [lc / ln for _, _, _, lc, ln, _, _ in comparisons]
    rates = []
    for draw in draws:
        seed, setting = main_setting(draw)
        local, _, income = population(seed, {**gz_v5.P, **setting})
        boundaries = np.quantile(income[local], local_percentiles)
        migrant_incomes = np.sort(income[~local])
        counts = np.searchsorted(migrant_incomes, boundaries, side="right")
        rates.append(counts / len(migrant_incomes))
    limits = 100 * np.quantile(rates, [0, .05, .5, .95, 1], axis=0).T

    path = Path(__file__).with_name("migrant_income_check.csv")
    with path.open("w", newline="") as stream:
        writer = csv.writer(stream, lineterminator="\n")
        writer.writerow(["study", "income_period", "upper_band_edge_yuan", "local_count",
                         "local_total", "migrant_count", "migrant_total", "observed_local_pct",
                         "observed_migrant_pct", "model_migrant_min_pct", "model_migrant_p05_pct",
                         "model_migrant_median_pct", "model_migrant_p95_pct", "model_migrant_max_pct"])
        for row, quantiles in zip(comparisons, limits):
            _, _, _, lc, ln, mc, mn = row
            writer.writerow([*row, round(100 * lc / ln, 3), round(100 * mc / mn, 3),
                             *np.round(quantiles, 3)])


if __name__ == "__main__":
    main()
