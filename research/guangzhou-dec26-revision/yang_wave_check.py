"""Aggregate-only reconstruction of Yang's published input mapping, by wave."""

import ast, pathlib, zipfile, subprocess, hashlib, os
import numpy as np
import pandas as pd

R = pathlib.Path(__file__).resolve().parent
z = R / "frozen/yang/economies-14-00415-s001.zip"
assert (
    hashlib.sha256(z.read_bytes()).hexdigest()
    == "3e5f4e1d9fbdcd15ee6c46dacbc076a08b1d066e217f8e89bdf2510330f73299"
)
with zipfile.ZipFile(z) as archive:
    members = [
        m for m in archive.namelist() if m.endswith("data_processing_submission.py")
    ]
    assert len(members) == 1
    s = archive.read(members[0]).decode()
tree = ast.parse(s)
names = [
    "make_year_panel",
    "add_tutoring_participation_vars",
    "compute_eq_size_from_famconf",
    "harmonize_year",
]
nodes = [
    v
    for v in tree.body
    if (isinstance(v, ast.FunctionDef) and v.name in names)
    or (
        isinstance(v, ast.Assign)
        and any(getattr(t, "id", "") in ("MAPS", "CANON") for t in v.targets)
    )
]
ns = {"pd": pd, "np": np}
exec(compile(ast.Module(body=nodes, type_ignores=[]), "author_source", "exec"), ns)
data = pathlib.Path(os.environ.get("CFPS_ROOT", pathlib.Path.home() / "Downloads/CFPS"))
out = []
coverage = []
for y in [2020, 2022]:

    def read(part, cols):
        p = next((data / str(y)).rglob(f"cfps{y}{part}_*.dta"))
        with pd.read_stata(p, iterator=True) as reader:
            available = reader.variable_labels()
        return pd.read_stata(
            p, columns=[c for c in cols if c in available], convert_categoricals=False
        ).rename(columns={f"fid{str(y)[2:]}": "fid"})

    yy = str(y)[2:]
    fid = "fid" + yy
    common = [
        "pid",
        fid,
        "age",
        "wd5total",
        "wd501b",
        "wd503r",
        "wt1",
        "wt2",
        "provcd" + yy,
        "rswt_natcs" + yy + "n",
        "fincome1",
    ]
    person = read("person", common)
    child = read("childproxy", common)
    fc = read("famconf", ["pid", fid, "age", "birthy"])
    hh = read(
        "famecon", [fid, "fincome1", "provcd" + yy, "wd5total", "wd501b", "wd503r"]
    )
    frame = ns["make_year_panel"](person, child, fc, hh)
    frame = ns["harmonize_year"](ns["add_tutoring_participation_vars"](frame, y), y)
    eq = ns["compute_eq_size_from_famconf"]({y: fc})
    frame = frame.merge(eq, on=["year", "fid"], how="left")
    # Positive province CPI, household equivalence and common scaling cancel in
    # the sign and expenditure/income ratios. Exclude invalid province or equivalence.
    f = frame[
        frame.age.between(12, 18)
        & frame.hh_inc_net.gt(0)
        & frame.eq_size.gt(0)
        & frame.provcd.between(11, 65)
    ].copy()
    for c in [
        "edu_total",
        "edu_school",
        "edu_tutor",
        "tutor_class_part",
        "hh_inc_net",
        "w_ind_xs",
    ]:
        f[c] = pd.to_numeric(f[c], errors="coerce").astype(float)
    school = f.edu_school.fillna((f.edu_total - f.edu_tutor).clip(lower=0))
    tutor = f.edu_tutor.fillna((f.edu_total - school).clip(lower=0))

    def classify(expenditure):
        return np.where(
            expenditure.gt(0) | f.tutor_class_part.eq(1),
            1.0,
            np.where(f.tutor_class_part.isna(), np.nan, 0.0),
        )

    pred = classify(tutor)
    reported = classify(f.edu_tutor)
    # Independent evaluation of the three-valued indicator in base R.
    # Only counts by indicator pattern travel to R through standard input.
    for indicator, numeric in [(tutor, pred), (f.edu_tutor, reported)]:
        v = (
            pd.DataFrame(
                {
                    "spend": np.where(
                        indicator.isna(), np.nan, indicator.gt(0).astype(float)
                    ),
                    "class": f.tutor_class_part,
                }
            )
            .value_counts(dropna=False)
            .rename("n")
            .reset_index()
        )
        expr = 'd<-read.csv(file("stdin"),check.names=FALSE); y<-as.integer((!is.na(d$spend) & d$spend>0) | d$class==1); cat(sprintf("%.14f",weighted.mean(y,d$n,na.rm=TRUE)))'
        actual = float(
            subprocess.check_output(
                ["Rscript", "-e", expr],
                input=v.to_csv(index=False, na_rep="NA").encode(),
            )
        )
        assert abs(actual - np.nanmean(numeric)) < 1e-12
    coverage.append(
        dict(
            year=y,
            fraction_with_defined_indicator=float(np.isfinite(pred).mean()),
            valid_cases_age15_or_older=float(
                f.loc[np.isfinite(pred), "age"].ge(15).mean()
            ),
            source_population_age15_or_older=float(f.age.ge(15).mean()),
        )
    )
    for label, v in [
        ("residual spending allowed", pred),
        ("reported spending only", reported),
    ]:
        ok = np.isfinite(v)
        wd = ok & f.w_ind_xs.gt(0)
        assert ok.sum() > 30 and wd.sum() > 30
        out.append(
            dict(
                year=y,
                definition=label,
                age_eligible_rounded=round(len(f) / 10) * 10,
                valid_rounded=round(ok.sum() / 10) * 10,
                unweighted=np.mean(v[ok]),
                weighted=np.average(v[wd], weights=f.w_ind_xs[wd]),
            )
        )
pd.DataFrame(coverage).to_csv(R / "yang_coverage.csv", index=False)
result = pd.DataFrame(out)
result.to_csv(R / "yang_wave_check.csv", index=False)
print(result.to_string(index=False))
