# Geographic sensitivity of the frontier mechanism

```sh
python hydraulic/cascade_geography.py --region china
python hydraulic/cascade_geography.py --region europe
python hydraulic/geography_summary.py
```

The run uses the existing two geographic catchment datasets, 12 districts per geography, seven-state starts, 24 matched draws and 2,000 synthetic years. The full cascade rules remain active, including reinvestment, coalitions, floods, labor-loss episodes, political transitions and the succession check. Each seed has the same initial partition and shocks across settings within a region. The original Python replication of Appendix A.6 remains separate from this geographic extension.

## What varies

- **Pressure profile:** the northern side alone versus equal contributions from the north, south, west and east edges of each study window. Each source attenuates away from its geographic entry catchments over the network. Sources are normalized to give identical *population-weighted gross pressure* for the same total intensity. Polities can still face very different local and fiscal loads.
- **Severity:** 0.75 or 1.30 times the draw's common pressure scale. The labels moderate and severe are experiment settings and were not fitted to historical attacks.
- **Geographic reach:** A flat projection control eliminates the distance penalty in fiscal defense and contests, while retaining the mapped exposure, seat choice, and geography of administrative reach. The distance setting makes projection fall with network distance. The terrain setting also raises routes' costs with measured relief and elevation differences. It gives low-gradient downstream connections a transport discount and long bridging links a crossing surcharge. Both route variants are centroid-network approximations. Neither reconstructs actual roads, navigable reach, route choices, or the Eurasian steppe boundary.

## How the original mechanism enters

For each polity, each district it controls is considered as a capital. At a district the amount of investment needed is **local gross pressure plus a quadratic penalty for distance from that capital**. The least investment covering 60% of the polity's modeled population is computed for each candidate capital. The model chooses the lowest required investment, breaking ties by minimizing population-weighted travel distance. Its budget then pays the quadratic cost of that investment. This translates the original frontier-pressure, distance-loss, and population-protection mechanism to the geographic model. It uses a local protection constraint without the paper's downstream blocking rule or analytical two-stage equilibrium.

Separately, in the distance and terrain settings, a state's existing political/military capacity loses effectiveness away from its center for both challenges and defense. Long distances also reduce the probability that the takeover of one district immediately absorbs the other state's entire territory. These extensions apply equally on both maps and independently of the threat direction. The output separates distance from additional terrain friction to make their consequences visible.

The comparison uses synthetic pressure edges shared across the regions. Matching the paper's China-like and Europe-like threat descriptions is a comparison across scenario cells; it is not a dated reconstruction of threats. Results are scenario counts, and the outcome metrics have the same meaning as in the [cascade experiment](CASCADES.md).

## Outputs

`geography-results/` contains regional summaries, seed-level endpoints, paired contrasts, distance diagnostics, and a plot of first unification. An ununified trajectory is right-censored at the study horizon for timing comparisons. `route-distances.csv` reports modeled routes in equivalent kilometers, not literal road distances.

## Out-of-seed stress tests

```sh
python hydraulic/geography_stress.py --region china
python hydraulic/geography_stress.py --region europe
python hydraulic/geography_stress_summary.py
```

This extension uses seeds starting at 1007, with both severe frontier profiles and the same fiscal and political rules. Each sensitivity changes one assumption relative to the terrain reference: three or one starting state, half or 1.5 times the distance penalty, 45% or 75% required coverage, or matching the maps' median seat-to-seat route distance to 2,000 equivalent kilometers. The latter rescales the whole path matrix, including external-threat attenuation. It preserves relative route costs within each map and keeps each map's physical topology, population and agricultural inputs. It tests sensitivity to overall route scale and is not a separate reconstruction of travel.

The unified start measures whether a unified beginning persists to the end. It is excluded from the newly unified-by-year-250 comparison. The output in `geography-stress-results/` keeps these runs separate from the original seeds. No settings are fitted to the historical China–Europe difference.
