"""Summarise alternative score windows on the original full design, without rerunning cohorts."""

from pathlib import Path
import pandas as pd

root = Path(__file__).resolve().parent
draws = pd.read_csv(root / "draws.csv")
eligible = draws.loc[
    draws.error.isna()
    & (draws.local_demand < 0.90)
    & draws.rev26_pre_share.between(0.15, 0.30)
    & draws.rev26_post_share.between(0.20, 0.40)
    & draws.rev26_pre_ratio.between(2.5, 6)
]
assert len(eligible) == 753
windows = [
    ("Frozen", 0.08, 0.17, 342),
    ("Anhui", 0.08, 0.10, 79),
    ("CFPS bracket", 0.07, 0.19, 437),
    ("Wide bracket", 0.05, 0.20, 541),
    ("Wider Anhui", 0.07, 0.11, 163),
    ("Jilin", 0.0341, 0.0541, 90),
    ("No score screen", 0, 1, 753),
]
rows = []
for name, low, high, count in windows:
    group = eligible.loc[eligible.rev26_R2zk.between(low, high)]
    assert len(group) == count
    row = dict(
        screen=name,
        settings=count,
        gap=(100 * (group.rev26_rich40 - group.rev26_poor40)).median(),
    )
    for label in ["poor10", "rich10", "poor40", "rich40"]:
        row[label] = 100 * group["rev26_" + label].median()
    rows.append(row)
pd.DataFrame(rows).to_csv(root / "score_windows.csv", index=False)
