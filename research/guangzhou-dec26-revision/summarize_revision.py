from pathlib import Path
import numpy as np
import pandas as pd
from placement import save

r = Path(__file__).resolve().parent
x = pd.read_csv(r / "paired_runs.csv")
assert x.draw.nunique() == 342 and not x.duplicated(["draw", "arm"]).any()
x["academic_exclusion_able_migrants"] = 100 - x["acad_able_migrants"]
b = x.query("arm=='baseline'").set_index("draw")
save(b.reset_index())
basecols = [
    "top10_poor10",
    "top10_rich20",
    "top10_rich10",
    "top10_poor40",
    "top10_rich40",
    "top10_local",
    "top10_migrant",
    "top20_poor10",
    "top20_rich10",
    "public_migrants",
    "private_migrants",
    "acad_migrants",
    "exitp_able_migrants",
    "academic_exclusion_able_migrants",
    "acad_able_migrants",
    "acad_able_locals",
    "public_locals",
    "private_locals",
    "acad_locals",
    "gap",
]
out = []
for label, gg in x.groupby("arm"):
    g = gg.set_index("draw").sort_index()
    z = b.loc[g.index]
    for col in basecols:
        d = g[col] - z[col]
        out.append(
            dict(
                arm=label,
                measure=col,
                level=g[col].median(),
                delta=d.median(),
                delta_p05=d.quantile(0.05),
                delta_p95=d.quantile(0.95),
            )
        )
pd.DataFrame(out).to_csv(r / "scenario_summary.csv", index=False)
t = (
    x[x.beta.notna()]
    .groupby("arm")
    .apply(
        lambda g: pd.Series(
            dict(
                beta=g.beta.median(),
                gain=g.gain.median(),
                shortfall=(g.gain - g.beta).median(),
                nonpositive=(g.beta <= 0).sum(),
                below=(g.beta < g.gain).sum(),
                gap=g.gap.median(),
            )
        ),
        include_groups=False,
    )
)
t.to_csv(r / "regression_summary.csv")
s = pd.read_csv(r / "split_attribution.csv")
assert len(s) == 264 * 6
names = ["home", "zone", "tutoring", "boarding", "routes", "kindergarten"]
out = []
for (label, group), gg in s.groupby(["split", "group"]):
    total = (gg.on - gg.off).mean()
    for k in names:
        out.append(
            dict(
                split=label,
                group=group,
                mechanism=k,
                points=gg[k].mean(),
                mean_contrast=total,
                share=100 * gg[k].mean() / total,
                rank_first=(gg[names].idxmax(axis=1) == k).sum(),
                n=len(gg),
            )
        )
pd.DataFrame(out).to_csv(r / "split_summary.csv", index=False)
a = pd.read_csv(r / "tutoring_attribution.csv")
assert len(a) == 342
pd.DataFrame(
    [
        dict(
            rule=k,
            points=a[k].mean(),
            share=100 * a[k].mean() / a[k + "_contrast"].mean(),
            total=a[k + "_contrast"].mean(),
        )
        for k in ["stronger", "equal", "weaker"]
    ]
).to_csv(r / "tutoring_share_summary.csv", index=False)
