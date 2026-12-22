"""Diagnose when crises change outcomes under concentrated frontier pressure."""
from pathlib import Path

import numpy as np

from crisis_experiment import ARMS, Geography, PARAMETERS, REGIONS, layers, sample, setup, simulate, write

OUT = Path(__file__).resolve().parent / "crisis-stress-results"
CASES = {
    "no_alliances": (1, 1, 1, 1, 0),
    "no_alliances_no_floods": (0, 1, 1, 1, 0),
    "no_alliances_no_pandemics": (1, 0, 1, 1, 0),
    "no_alliances_no_natural_shocks": (0, 0, 1, 1, 0),
    "strong_frontier": (1, 1, 1, 1, 1),
    "strong_frontier_no_natural_shocks": (0, 0, 1, 1, 1),
    "strong_frontier_no_breakaways": (1, 1, 0, 1, 1),
}

def main():
    OUT.mkdir(exist_ok=True)
    seeds = range(7, 103)
    samples = [sample(seed, 2000) for seed in seeds]
    parameters = {name: np.array([s[0][name] for s in samples]) for name in PARAMETERS}
    shocks = tuple(np.stack([s[index] for s in samples], axis=1) for index in range(1, 6))
    ARMS.update(CASES)
    elevated = {**parameters, "frontier": 1.5 * parameters["frontier"]}
    output, endpoints = [], []
    for region in REGIONS:
        geo = Geography.load(region)
        initial = np.stack([setup(geo, seed) for seed in seeds])
        layer = layers(geo)
        for name in CASES:
            random = (elevated if name.startswith("strong_frontier") else parameters, *shocks)
            events, states, survives, _, _ = simulate(geo, layer, initial, random, name, 1)
            output.append(dict(region=region, case=name, runs=len(seeds),
                               ending_unified=int((states == 1).sum()),
                               ending_three_plus=int((states >= 3).sum()),
                               original_pair_survives=int(survives.sum()),
                               any_breakaway=int((events["breakaways"] > 0).sum()),
                               **{f"mean_{key}": value.mean() for key, value in events.items()}))
            for i, seed in enumerate(seeds):
                endpoints.append(dict(region=region, case=name, seed=seed, final_states=states[i],
                                      original_pair_survives=survives[i],
                                      **{key: value[i] for key, value in events.items()}))
            print(f"{region}: {name} complete", flush=True)
    write(OUT / "summary.csv", output)
    write(OUT / "endpoints.csv", endpoints)

if __name__ == "__main__":
    main()
