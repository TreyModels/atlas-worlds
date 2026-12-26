"""Repeated-cohort precision checks on a systematic spread of frozen setting IDs."""

from comparisons import (
    ROOT,
    ref,
    model,
    main_setting,
    masks,
    outcomes,
    price,
    fixed_senior,
)
from concurrent.futures import ProcessPoolExecutor
import numpy as np
import pandas as pd


def one(task):
    i, j = task
    seed, kw = main_setting(i)
    newseed = int(np.random.SeedSequence([seed, 812012, j]).generate_state(1)[0])
    b = model.run(n=40000, seed=newseed, **kw)
    g = masks(b)
    v = outcomes(b, g)
    c = model.run(
        n=40000,
        seed=newseed,
        **{
            **kw,
            "migrant_arm": True,
            "public_junior": 0.46,
            "senior_eligible": 29451 / 31652,
            "fee_offers": price,
        },
    )
    a = outcomes(c, g)
    t = outcomes(fixed_senior(b, -1), g)
    return dict(
        draw=i,
        repeat=j,
        migrant=a["top10_migrant"] - v["top10_migrant"],
        local40_gap=a["gap"] - v["gap"],
        weaker_tutor_gap=t["gap"] - v["gap"],
    )


if __name__ == "__main__":
    ids = np.array(sorted(ref.index))[np.linspace(0, len(ref) - 1, 16, dtype=int)]
    with ProcessPoolExecutor(2) as pool:
        data = list(pool.map(one, [(int(i), j) for i in ids for j in range(6)]))
    pd.DataFrame(data).to_csv(ROOT / "paired_precision.csv", index=False)
