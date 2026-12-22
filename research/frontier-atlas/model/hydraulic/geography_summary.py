"""Check paired scenario results, report contrasts, and plot unification timing."""
import csv
from collections import defaultdict
from itertools import product
from statistics import mean

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

from cascade_geography import MODES, OUT, PRESSURES, REGIONS, SEVERITY, Geography, physical_graph, write


def read(region, kind):
    with (OUT/f"{region}-{kind}.csv").open(newline="") as file:
        return list(csv.DictReader(file))


def main():
    runs = [r for region in REGIONS for r in read(region,"endpoints")]
    paths = [r for region in REGIONS for r in read(region,"trajectories")]
    years = max(int(r["year"]) for r in paths)
    groups = defaultdict(dict)
    for row in runs:
        identity = row["region"], int(row["seed"])
        arm = row["geography"], row["pressure"], row["severity"]
        assert arm not in groups[identity]
        groups[identity][arm] = row
        assert 1 <= int(row["final_states"]) <= 12
    expected = set(product(MODES, PRESSURES, SEVERITY))
    assert all(set(g)==expected for g in groups.values())
    seed_sets = [{seed for r,seed in groups if r==region} for region in REGIONS]
    assert seed_sets[0] == seed_sets[1]
    tests = []
    for route, pressure, severity in expected:
        if route == "flat":
            tests.append(("terrain_vs_flat", ("terrain",pressure,severity), (route,pressure,severity)))
        if route == "distance":
            tests.append(("terrain_vs_distance", ("terrain",pressure,severity), (route,pressure,severity)))
        if pressure == "distributed":
            tests.append(("concentrated_vs_distributed", (route,"concentrated",severity), (route,pressure,severity)))
        if severity == "moderate":
            tests.append(("severe_vs_moderate", (route,pressure,"severe"), (route,pressure,severity)))
    contrasts = []
    for region in REGIONS:
        matching = [g for (r,_),g in groups.items() if r==region]
        for test, on, off in sorted(tests):
            a,b = [g[on] for g in matching], [g[off] for g in matching]
            def year(row):
                return int(row["first_unified"]) or years+1
            def early(row):
                return int(0<int(row["first_unified"])<=250)
            delta = [year(x)-year(y) for x,y in zip(a,b)]
            effect = [early(x)-early(y) for x,y in zip(a,b)]
            contrasts.append(dict(region=region, test=test, arm=" / ".join(on), control=" / ".join(off),
                                  pairs=len(delta), earlier=sum(d<0 for d in delta),
                                  later=sum(d>0 for d in delta), extra_unified_by_250=sum(effect),
                                  mean_end_state_change=mean(int(x["final_states"])-int(y["final_states"])
                                                             for x,y in zip(a,b))))
    write(OUT/"paired-contrasts.csv",contrasts)

    fig, axes = plt.subplots(2,2,sharex=True,sharey=True,figsize=(11,7.8),layout="constrained")
    years_axis=np.arange(years+1)
    for j,region in enumerate(REGIONS):
        for i,severity in enumerate(SEVERITY):
            ax=axes[i,j]
            for geography,pressure in product(MODES,PRESSURES):
                t=np.array([int(r["first_unified"]) for r in runs if
                            (r["region"],r["geography"],r["pressure"],r["severity"]) ==
                            (region,geography,pressure,severity)])
                fraction=((t[:,None]>0)&(t[:,None]<=years_axis)).mean(axis=0)
                style={"flat":"#99998e","distance":"#ad6742","terrain":"#356d59"}
                ax.step(years_axis,fraction,where="post",color=style[geography],
                        linestyle="-" if pressure=="concentrated" else "--",
                        label=f"{geography.title()} · {pressure}")
            ax.set(title=f"{region.title()} · {severity} pressure",xlabel="Synthetic year",
                   ylabel="Share ever unified",ylim=(0,1.03))
    handles,labels=axes[0,0].get_legend_handles_labels()
    fig.legend(handles,labels,ncol=3,loc="outside lower center",frameon=False)
    fig.savefig(OUT/"geographic-sensitivity.png",dpi=170)
    distance_rows=[]
    for region in REGIONS:
        geo=Geography.load(region)
        for flag in (0,1):
            paths, anchors=physical_graph(geo,flag)
            between=paths[:,anchors]
            for i,j in zip(*np.triu_indices(len(anchors),1)):
                distance_rows.append(dict(region=region,terrain=flag,seat_a=i,seat_b=j,cost_km=between[i,j]))
    write(OUT/"route-distances.csv",distance_rows)
    print(f"Verified {len(runs)} trajectories and {len(contrasts)} matched contrasts")


if __name__ == "__main__":
    main()
