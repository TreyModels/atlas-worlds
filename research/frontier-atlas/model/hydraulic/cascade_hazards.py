"""Separate flood and pandemic effects in the seven-state fully enabled case."""

from cascade_experiment import OUT, Geography, REGIONS, compile_network, layers, scenarios, simulate, starts, write


def main():
    seeds = list(range(7, 55))
    world = scenarios(seeds, 2000)
    rows = []
    for region in REGIONS:
        geo = Geography.load(region)
        regional = layers(geo)
        components = compile_network(regional[2])
        initial = starts(geo, seeds, 7)
        for code, label in ((2, "floods_only"), (3, "pandemics_only")):
            outcome, _, _ = simulate(geo, regional, components, initial, world, 1, 1, code)
            rows.extend(dict(region=region, shocks=label, seed=seed,
                             **{key: v[i] for key, v in outcome.items()})
                        for i, seed in enumerate(seeds))
            print(f"{region}: {label} complete", flush=True)
    OUT.mkdir(exist_ok=True)
    write(OUT / "individual-hazards.csv", rows)

if __name__ == "__main__":
    main()
