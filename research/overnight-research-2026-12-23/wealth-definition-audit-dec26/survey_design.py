"""Aggregate-only independent fixed-grade estimates from authorized DHS PR files.

Run after audit.py, passing the root containing the local DHS releases. Taylor
linearization is at PSU level, with weights, strata, and full-domain covariance.
No individual or cluster records are written.
"""

import sys
from pathlib import Path

import numpy as np
import pandas as pd
import pyreadstat
from scipy.stats import t

out = Path(__file__).resolve().parent
raw = Path(sys.argv[1])
files = {
    "KHM": ["KHPR51FL.SAS7BDAT", "KHPR82FL.SAS7BDAT"],
    "IDN": ["IDPR42FL.DTA", "IDPR71FL.DTA"],
    "PHL": ["PHPR41FL.SAS7BDAT", "PHPR71FL.SAS7BDAT"],
}
baseline = pd.read_csv(out.parent / "global-history-dec26/wealth_pairs.csv")
baseline = baseline[baseline["sample"].eq("all")].set_index(["code", "stage"])
wave_rows, systems = [], []
for code, waves in files.items():
    entry = 7 if code == "IDN" else 6
    grades = (
        [
            ("fixed_pre_reform", 10, 10),
            ("reported_2017_structure", 11, 11),
            ("grade_only_change", 11, 10),
            ("age_band_only_change", 10, 11),
        ]
        if code == "PHL"
        else [("fixed", 12, 12)]
    )
    all_est = {}
    for wave, filename in enumerate(waves):
        (path,) = raw.rglob(filename)
        read = (
            pyreadstat.read_dta if path.suffix == ".DTA" else pyreadstat.read_sas7bdat
        )
        _, meta = read(str(path), metadataonly=True)
        fields = "hv005 hv021 hv022 hv023 hv103 hv105 hv108 hv270".split()
        chosen = [k for k in meta.column_names if k.lower() in fields]
        df, _ = read(str(path), usecols=chosen)
        df.columns = df.columns.str.lower()
        # PH 2003 has no hv022. Use the available design domains (17 regions)
        # as coarse variance strata; finer master-sample strata are unavailable here.
        stratum = "hv023" if filename.startswith("PHPR41") else "hv022"
        df = df[df.hv005.gt(0)].reset_index(drop=True)
        assert df[[stratum, "hv021"]].notna().all().all()
        assert df.groupby("hv021")[stratum].nunique().max() == 1
        stage_year = ["start", "end"][wave]
        for definition, upper, age_grade in grades:
            # Use the original ten-grade boundary in the earlier Philippine survey in both scenarios.
            ug = 10 if code == "PHL" and wave == 0 else upper
            age_upper = 10 if code == "PHL" and wave == 0 else age_grade
            for age_shift in [0, 1]:
                # Alternative interview-age band one year older to assess school-year timing.
                psu = df[[stratum, "hv021"]].copy()
                vals, cells = [], []
                for level, last in [("primary", 6), ("upper_secondary", ug)]:
                    first_age = (
                        entry
                        + (6 if level == "primary" else age_upper)
                        - 1
                        + 3
                        + age_shift
                    )
                    for wealth, quint in [("poor", 1), ("rich", 5)]:
                        mask = (
                            df.hv103.eq(1)
                            & df.hv105.between(first_age, first_age + 2)
                            & df.hv108.between(0, 35)
                            & df.hv270.eq(quint)
                        )
                        w = df.hv005.where(mask, 0.0)
                        y = df.hv108.ge(last)
                        assert mask.sum() >= 30 and df.loc[mask, "hv021"].nunique() >= 2
                        est = (w * y).sum() / w.sum()
                        col = level + "_" + wealth
                        psu[col] = 100 * w * (y - est) / w.sum()
                        cells.append(
                            dict(
                                code=code,
                                wave=filename.split(".")[0],
                                definition=definition,
                                age_shift=age_shift,
                                stage=level,
                                wealth=wealth,
                                finishing_grade=last,
                                first_interview_age=first_age,
                                n_rounded=int(round(mask.sum() / 10) * 10),
                                estimate_pp=100 * est,
                                uis_pp=baseline.loc[
                                    (code, level), wealth + "_" + stage_year
                                ],
                                strata_variable=stratum,
                            )
                        )
                        vals.append(est * 100)
                totals = psu.groupby([stratum, "hv021"]).sum()
                covariance = np.zeros((4, 4))
                singles = 0
                for _, grp in totals.groupby(level=0):
                    a = grp.to_numpy()
                    n = len(a)
                    if n > 1:
                        centered = a - a.mean(axis=0)
                        covariance += (n / (n - 1)) * centered.T @ centered
                    else:
                        singles += 1
                        # Grand mean of PSU influences is zero by construction.
                        covariance += a.T @ a
                df_design = len(totals) - totals.index.get_level_values(0).nunique()
                for cell, se in zip(cells, np.sqrt(np.diag(covariance))):
                    wave_rows.append(
                        dict(
                            **cell,
                            design_se_pp=se,
                            singleton_strata=singles,
                            psus=len(totals),
                            design_df=df_design,
                        )
                    )
                all_est[wave, definition, age_shift] = (
                    np.array(vals),
                    covariance,
                    df_design,
                )
    for definition, _, _ in grades:
        for age_shift in [0, 1]:
            v0, cov0, df0 = all_est[0, definition, age_shift]
            v1, cov1, df1 = all_est[1, definition, age_shift]
            for metric, coeff in [
                ("upper_minus_primary", [1, -1, -1, 1]),
                ("upper_only", [0, 0, -1, 1]),
            ]:
                c = np.array(coeff)
                estimate = (v1 - v0) @ c
                s0, s1 = c @ cov0 @ c, c @ cov1 @ c
                sd = np.sqrt(s0 + s1)
                dof = (s0 + s1) ** 2 / (s0**2 / df0 + s1**2 / df1)
                half = t.ppf(0.975, dof) * sd
                systems.append(
                    dict(
                        code=code,
                        definition=definition,
                        age_shift=age_shift,
                        metric=metric,
                        estimate_pp=estimate,
                        se_pp=sd,
                        lo95=estimate - half,
                        hi95=estimate + half,
                    )
                )
for data, name in [(wave_rows, "design_cells"), (systems, "design_contrasts")]:
    pd.DataFrame(data).to_csv(out / (name + ".csv"), index=False, float_format="%.5f")
