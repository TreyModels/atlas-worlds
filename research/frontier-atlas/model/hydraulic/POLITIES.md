# Side-by-side polity experiments

Run from the project directory with the packages in `hydraulic/requirements.txt`. This browser-free implementation uses NumPy/SciPy and writes charts with Matplotlib.

```sh
python hydraulic/polity_experiment.py --draws 24
python hydraulic/polity_summary.py
```

The primaries are two-state starts, with one- and three-state sensitivity runs. The simulation follows each start for 30 years. It runs all eight settings of the three binary mechanisms and two same-total-pressure dispersed controls. The same 24 seeds are used on both geographies. Each seed fixes the initial partition within a region/start, the yearly external-pressure and flood multipliers, a local harvest disturbance for every district, the common three-year harvest shock, and the behavioral parameters. Capacity begins at 0.10 everywhere.

## Physical and political inputs

Each region is a sample of hydrological catchments between chosen geographic bounds. Europe retains the earlier grid's 25°W–42°E and 34°N–72°N extent. The China study window uses 98°E–123°E and 21°N–42°N. The latter is oriented to Qing China's core agrarian geography and does not represent a Qing border. Modern elevation and climate inform the farm proxy. Catchment area and agricultural potential jointly proxy population. No actual jurisdiction, modern or historical, is assumed within either window.

[HydroBASINS East Asia](https://data.hydrosheds.org/file/hydrobasins/standard/hybas_as_lev06_v1c.zip) supplies the China layer in the same format as the earlier Europe layer. Both tables can be rebuilt with `prepare.py` and the data listed in the [hydraulic README](README.md). To rebuild China, add the Asia shapefile and its sidecars to the input directory and pass `--region china`.

A geographic minimum spanning tree over catchment centroids is cut into 12 connected districts per region, approximately balancing the population proxy. A second tree partition assigns districts to initial states and permutes the choice among nearly balanced cuts across seeds. Contiguity is with respect to this simplified geographic network; short water crossings and mountain barriers are represented by geographic distance alone. The district crosswalk and each starting partition are exported.

## Mechanisms and common transition rule

- Baseline fiscal revenue depends on modeled harvest and current fiscal capacity. Governments pay fixed overhead and distance-based administration costs. They can pick the minimum-distance administrative center among their districts.
- **Frontier pressure** adds geographically attenuated costs. A larger state can spread those costs across its fiscal base in the reduced-form equation. North-only and equal four-direction profiles have a common total resource pressure before accounting for political organization. These directions are experimental conditions, not reconstructed events.
- **Tilly** adds costs at contested internal boundaries. Persistent fiscal capacity moves toward a higher target where political rivalry and a proxy for commercial access coincide. The same learning rule applies on both geographies. There are no historical tax or debt series in this simulation.
- **Hydraulic** adds benefits of coordinating downstream projects along observed catchment links. Projects spanning borders can produce separate agreements if both polities can finance them. Internal projects receive lower modeled coordination costs. Gaining an agreement creates no territorial change.
- Each year compares the existing state map with all adjacent mergers and all connected two-way splits available in the tree. The model takes at most one move that raises *aggregate* fiscal surplus after a switch cost. This imposes a transferable-surplus decision rule. It allows neither strategic vetoes nor endogenous enforcement and is not the original paper's equilibrium concept. Capacity persists at district level after borders move.

The benefits and costs above are model inputs. The number, location and timing of agreements, mergers, and splits are outputs. The runs test sensitivity to these mechanisms under the specified transition rule. They do not calibrate or predict historical states.

## Outputs

- `polity-results/summary.csv` provides each arm's mean endpoints and the number of seeds ending in one polity.
- `polity-results/state-trajectories.png` compares mean state counts over time. The shaded years contain the common harvest shock.
- `polity-results/paired-contrasts.csv` compares each arm with its same-seed baseline. `factorial-effects.csv` averages the on/off comparisons over all four settings of the other two mechanisms.
- `polity-results/endpoints.csv`, `trajectories.csv`, `starting-partitions.csv`, and `catchment-districts.csv` contain simulation outcomes and geographic assignments.

## Millennium runs

```sh
python hydraulic/polity_long.py --years 2000 --draws 24
```

Requires a C compiler (`cc`) in addition to the Python dependencies. The runner compiles a temporary numerical library to score the same adjacent-merger and connected-split candidates. It verifies the first 30 years against the original Python implementation for two seeds in every region, starting count, and arm. The original short-run source and results are retained.

The extension keeps the full first 30 years of each run. It then appends stochastic annual harvest, flood, and pressure multipliers from the same ranges, plus recurring three-year harvest shocks. Onsets are spaced 25–70 years apart after the first extra event, with effective harvest multipliers of 0.55–0.80. All shocks are paired across regions, starting configurations, and mechanism combinations for each seed. Geography, transport, technology, hazard distributions and rules remain stationary. These are elapsed synthetic years rather than labeled historical periods. Holding territory for 2,000 years in this model is evidence about its transition rules, not the durability of an actual historical polity.

Outputs in `long-results/` include yearly political events with the resulting partitions, repeated state counts, year-1,000 and year-2,000 run endpoints, and mean trajectories. A first unified year of 0 indicates that the run already started unified. The year-1,000 checkpoint and year-2,000 result come from the same trajectory.
