from pathlib import Path
import numpy as np
import pandas as pd

root = Path(__file__).resolve().parent
d = pd.read_csv(root / "draws.csv").set_index("draw")
dest = pd.read_csv(root / "destinations.csv").set_index("draw")
kept = d[(d.rev26_accepted4 == 1) & (d.local_demand < 0.9)]
assert set(kept.index) == set(dest.index) and len(kept) == 342
joined = dest.join(
    kept[["rev26_R2zk", "rev26_poor40", "rev26_rich40"]], validate="one_to_one"
)
assert np.allclose(joined["top10_poor40"], joined["rev26_poor40"])
labels = {
    "poor10": "Poorest tenth",
    "rich10": "Richest tenth",
    "poor40": "Poorest 40%",
    "rich40": "Richest 40%",
    "rich20": "Richest fifth",
}


def save(extra=None):
    m = joined.copy()
    if extra is not None:
        for k, a in [
            ("top10_rich20", "top10_rich20"),
            ("cum0.200_rich20", "top20_rich20"),
        ]:
            m[k] = extra.set_index("draw")[a] / 100
            assert m[k].notna().all()
    results = []
    for tag, dd in [
        ("Guangzhou baseline", m),
        ("Anhui comparison", m[m.rev26_R2zk.between(0.08, 0.10)]),
    ]:
        assert len(dd) == (342 if tag.startswith("Guangzhou") else 79)
        for g, lab in labels.items():
            if "top10_" + g not in dd:
                continue
            for dest_tag, stem in [
                ("Final top 10%", "top10_"),
                ("Final top 20%", "cum0.200_"),
            ]:
                arr = dd[stem + g] * 100
                results.append(
                    [tag, lab, dest_tag, len(dd), *np.quantile(arr, [0.5, 0.05, 0.95])]
                )
        for hi, lo in [
            ("rich40", "poor40"),
            ("rich10", "poor10"),
            ("rich20", "poor10"),
        ]:
            if "top10_" + hi not in dd:
                continue
            for dest_tag, stem in [
                ("Final top 10%", "top10_"),
                ("Final top 20%", "cum0.200_"),
            ]:
                arr = 100 * (dd[stem + hi] - dd[stem + lo])
                results.append(
                    [
                        tag,
                        hi + " minus " + lo,
                        dest_tag,
                        len(dd),
                        *np.quantile(arr, [0.5, 0.05, 0.95]),
                    ]
                )
    out = pd.DataFrame(
        results,
        columns=[
            "screen",
            "family_group",
            "outcome",
            "settings",
            "median",
            "p05",
            "p95",
        ],
    )
    out.to_csv(root / "placement.csv", index=False)
    print(
        out.pivot(index="family_group", columns=["screen", "outcome"], values="median")
        .round(1)
        .to_string()
    )


if __name__ == "__main__":
    comp = root / "paired_runs.csv"
    save(pd.read_csv(comp).query("arm=='baseline'") if comp.exists() else None)
