"""Perturb the fixed 79-system table under explicit cross-system error assumptions."""

from pathlib import Path
import numpy as np
import pandas as pd

out = Path(__file__).resolve().parent
d = pd.read_csv(out / "systems.csv")
rng = np.random.default_rng(26122026)
results = []
# These are assumed SEs of each country's full change contrast, not SEs per cell.
# Three available survey-design reconstructions inform the scale; 10 pp stress-tests it.
# Sample once per scenario and retain the same draws in all subsets.
for metric, col in [
    ("upper_minus_primary", "contrast"),
    ("upper_only", "upper_change"),
]:
    country_noise = rng.normal(size=(20000, len(d)))
    common_noise = rng.normal(size=(20000, 1))
    for sd in [3, 5, 10]:
        for rho in [0, 0.25, 1]:
            noise = sd * (
                np.sqrt(1 - rho) * country_noise + np.sqrt(rho) * common_noise
            )
            draws = d[col].to_numpy() + noise
            groups = [("all", d), ("stable", d[d.grade_status.eq("stable")])]
            groups += [
                (region, g[g.grade_status.eq("stable")])
                for region, g in d.groupby("region")
                if region != "Other systems"
            ]
            for name, g in groups:
                med = np.median(draws[:, g.index], axis=1)
                results.append(
                    dict(
                        metric=metric,
                        group=name,
                        n=len(g),
                        assumed_system_se=sd,
                        cross_system_error_correlation=rho,
                        observed_median=g[col].median(),
                        simulated_median_p025=np.quantile(med, 0.025),
                        simulated_median_p975=np.quantile(med, 0.975),
                    )
                )
pd.DataFrame(results).to_csv(
    out / "full_sample_sensitivity.csv", index=False, float_format="%.5f"
)
