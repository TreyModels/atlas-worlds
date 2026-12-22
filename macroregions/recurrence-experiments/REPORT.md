# Returning to scale and recovering a territory

*Research continuation · 22 December 2026 · Parent checkpoint c12e41e*

A region can contain another large state without a government recovering the territory of the state that fragmented. The new experiments make that distinction concrete. In each of four institutional treatments, four of eight fragmented East Asian histories produced a state that sustained one million km² for 50 years. None produced a government that sustained control of 80% of the former state's territory for that long within 500 years. Better collection capacity raised receipts but did little to change this territorial result.

The continuation follows the declared sequence in [PLAN.md](PLAN.md): measurement, initialization, controlled collapse and institutional inheritance. I checked the existing saved histories before running 304 new initialization histories and 40 branches from eight saved states. These are exploratory experiments with fixed rules and reconstructed inputs. The map realizations and branches do not constitute independent observations of historical regions.

## Which losses count?

The new measurement code reproduces all 288 published region, treatment, seed and size-threshold records. I then required longer qualifying spells and tested a lower exit threshold. A state must remain above the entry threshold at every five-year observation through confirmation; once confirmed, the regional measure permits a change in which government is largest. Return dates in these tables are confirmation dates. The later footprint experiment requires the same government throughout the qualifying spell.

| Million-km² definition, local-autonomy histories | East Asia: formed; lost; returned | Europe: formed; lost; returned |
|---|---|---|
| Single crossing; exit below 1m | 24; 10; 9 | 6; 1; 0 |
| 25-year high spell; exit below 1m | 23; 8; 7 | 3; 0; 0 |
| 50-year high spell; exit below 1m | 23; 8; 6 | 3; 0; 0 |
| 50-year high spell; exit below 0.8m | 23; 2; 2 | 3; 0; 0 |

Each number counts runs, not repeated events. With the last definition, East Asia's two confirmed returns took 475 and 690 years after loss. Both losses had at least 500 years of possible follow-up; one returned within that window. Europe has no eligible losses under either the 25- or 50-year requirement. The original European loss followed a high spell lasting only 15 years and left 95 years of follow-up, so its absence of return cannot carry a regional comparison.

The size cutoff changes the comparison too. At 500,000 km² with a 50-year high spell and an exit below 400,000 km², Europe has three histories with losses and two with observed returns; East Asia has no losses. At two million km² with the corresponding 80% exit rule, East Asia has two histories with losses and one with a return, while Europe never qualifies. There is no single regional return-rate estimate that these counts justify. [Measurement tables](measurement/summary.csv) · [Loss intervals](measurement/losses.csv) · [Figure](figures/measurement.png)

## What changes when the opening map changes?

The initialization tests use eight fresh dynamic seeds, 101–108. Each alternative has three map realizations, 501–503. The original-map control uses the same dynamic seeds. I filled unknown inhabited cells with synthetic governments, hid patches of known territory, and replaced all opening governments with synthetic connected partitions. The target partition scales are 20,000 and 60,000 km² of simulation-domain land. None of the generated political maps is a reconstruction of particular ancient governments.

| Initialization | Europe: median endpoint leader, million km² | East Asia: median endpoint leader, million km² |
|---|---:|---:|
| Original map | 0.96 | 2.76 |
| Fill unknown inhabited territory, across six maps | 1.31–1.62 | 3.26–4.09 |
| Hide 25% of known domain land, across three maps | 0.82–0.99 | 2.49–2.78 |
| Hide 50% of known domain land, across three maps | 0.80–0.83 | 2.47–2.75 |
| Replace all governments, 20k target, across three maps | 0.77–0.91 | 1.02–1.42 |
| Replace all governments, 60k target, across three maps | 1.00–1.34 | 1.13–1.55 |

Ranges describe medians across map realizations, not confidence intervals. Filling unknown territory increases leading-state size in both regions; it does not remove the original regional gap. Replacing all starting governments narrows the difference between paired map medians from 1.80 million km² in the control to 0.14–0.51 million. East Asia still has the larger median in all six corresponding synthetic-map comparisons. This leaves geography, population and agricultural inputs together; it does not isolate physical geography alone.

The realized maps also expose limits in the intervention. Filling unknown inhabited cells assigns governments to all estimated inhabitants but about 90% of in-window land. Small disconnected components force many governments below the partition target: the median domain area in the fill maps is only 2,000–12,918 km². The full synthetic maps come closer to their target scales, with medians around 17,580–18,291 and 51,000–55,313 km². Filling a blank cell also gives it the model's full initial collection authority. These results therefore test bundles of political coverage and initial fiscal organization, not historical coverage alone. [Map diagnostics](initialization/maps.csv) · [Per-map results](initialization/summary.csv) · [Paired differences](initialization/paired.csv) · [Figure](figures/initialization.png)

## What survives an imposed collapse?

I selected the first state in each original-map fresh-seed history to sustain one million km² for 50 years by elapsed year 1,500. All eight East Asian histories qualified, between years 515 and 945; none of the European histories did. Four European histories qualified under the regional measure later, in years 1,795–1,955. I kept the declared cutoff, so the collapse experiment has eight East Asian starting configurations and supplies no cross-region recovery comparison.

Each saved state has five 500-year branches: an undisturbed continuation and four branches with the focal government divided into four spatially balanced successors. The original ID retains the largest part. The four treatments cross retained versus reset collection authority with retained versus absent shared administrative records. The records treatment preserves authority in transfers among immediate successors on the former domain and halves its recovery time constant from 40 to 20 years there. It is a hypothetical rule for shared procedures; no administrative transport network is modeled.

| Branch, eight saved states each | Governments durably above 1m km² | Durable recovery of 80% of former territory | Median largest share of former territory at year 500 | Mean collection ratio over follow-up |
|---|---:|---:|---:|---:|
| Undisturbed | 8 | Not a recovery treatment | 96.3% | 97.8% |
| Fragmented; capacity retained | 4 | 0 | 38.5% | 93.9% |
| Fragmented; capacity reset | 4 | 0 | 38.5% | 88.1% |
| Fragmented; capacity and records retained | 4 | 0 | 38.5% | 96.8% |
| Fragmented; capacity reset, records retained | 4 | 0 | 38.5% | 93.5% |

The collection ratio is direct receipts on the frozen former footprint divided by receipts at full authority with that date's simulated surplus. It excludes tribute. The reported mean gives each of the 101 five-year observations equal weight and then averages across the eight saved states. Retaining records raises this ratio by 2.9 percentage points when capacity is retained and by 5.4 points when capacity is reset. Its average effect on the largest endpoint territorial share is 0.06 and 0.18 percentage points, respectively. No fragmented branch meets the durable 80% recovery criterion; all remain unresolved after 500 years. All eight undisturbed controls retain over 90% of the footprint at the endpoint. Their earlier confirmation of durable control is maintenance, not a return after collapse. [Outcomes](collapse/outcomes.csv) · [Paired differences](collapse/paired.csv) · [Figure](figures/collapse.png)

## What this changes for the next experiment

The model can generate another large government through expansion without reconstructing a former state's territory. Preserving local fiscal procedures alone produces little reconstruction under its cell-by-cell acquisition rule. That result makes coordinated political transfer a more useful next intervention than another undifferentiated strength bonus. I would test province-scale transfers against the cell rule on these same saved states, keeping the fiscal treatments separate, and measure whether they speed recovery of the old footprint or merely produce a different large state.

A regional comparison still needs comparable starting configurations. One further experiment could impose matched synthetic large states in both regions, declare their construction before execution, and then apply the same fragmentation. That would identify recovery conditional on constructed states and shared rules; it would not estimate recovery among naturally formed historical states. Dynamic seeds 109 onward remain unused for that or an independent confirmation. Before either extension, initial fiscal authority should be varied separately from political coverage, and the records treatment should be separated into its faster-recovery and transfer-preservation components.

The restartable engine reproduces seed 1 of both published local-autonomy trajectories at numerical tolerance, and all eight undisturbed snapshot branches reproduce their uninterrupted fresh-seed trajectories. Fourteen automated tests cover the measurement rules, partitioning, restart serialization and institutional treatment. Cross-file validation checks all 304 initialization histories and 40 branches, including endstates. [Replay instructions](REPRODUCE.md)
