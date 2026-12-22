# Crisis response and contingent legitimacy

Run from the project root with the dependencies in `hydraulic/requirements.txt`.

```sh
python hydraulic/legitimacy_experiment.py --region china
python hydraulic/legitimacy_experiment.py --region europe
python hydraulic/legitimacy_summary.py
```

Each arm begins with seven states on the existing China or Europe catchment geography. Thirty-two matched seeds are followed for 2,000 synthetic years. All arms retain terrain-weighted routes, the paper-inspired 60% frontier protection constraint, fiscal reinvestment, rival coalitions, succession tests, and political turnover. Severe northern and distributed pressure are run on both maps. All legitimacy strengths are crossed with both geographies and both pressure distributions. The zero case is run once because erosion of a bonus of zero is immaterial. Fixed recognition retains the effects of unity and ordinary recognition decay following fragmentation, but switches off specific erosion after compound crisis, defeat, or succession.

## Shocks

The draws distinguish local, regional and broad shocks. Local floods and epidemic losses can occur in individual districts. Regional floods cluster by drainage and proximity and regional epidemic losses cluster in nearby districts for up to three years. Rare compound basin floods last up to two years and broad mortality pulses up to four. Regional event intensity changes every 20 years. Episodes may overlap. Historical motivation comes from [Yellow River flood history](https://doi.org/10.1007/s13280-012-0290-5), [European flood-rich periods](https://doi.org/10.1038/s41586-020-2478-3), and [Ming–Qing regional disaster indices](https://doi.org/10.1029/2024gh001224). The rates, demographic losses, and footprints here are synthetic sensitivity settings. They are neither fitted catalogue frequencies nor actual flood outlines. The same random sequences drive both maps, while local hydrological exposure differs. The regional outbreak model applies aggregate demographic losses without representing a pathogen or transmission.

## Extraction, relief and recognition

All arms devote some cash and receipts to relief when disasters create a need. Unfunded relief, unmet fiscal obligations and emergency extraction raise a persistent grievance stock. An emergency levy raises current receipts and has a delayed cooperation cost through grievance. This implements the protection–extraction feedback suggested by [Tilly](https://doi.org/10.1017/CBO9780511628283.008). As the fiscal changes are common to all arms, this run does not separately identify their individual effects.

A new unified polity receives recognition, which can build further during continued unity, following the institutional interpretation informed by [Pines](https://press.princeton.edu/books/hardcover/9780691134956/the-everlasting-empire). Recognition affects remittances, contested authority and resistance to breakaway. Its size is zero, weak (maximum receipt multiplier increase of 0.10), or strong (0.24), separately from the emergency levy. In contingent runs, compound loss of fiscal solvency and unresolved relief can erode recognition, as can territorial defeat and succession. The benefit is granted on both maps for the experiment; it is not an assumption that one region is inherently more legitimate. Once a state fragments, retained recognition can decay even in the fixed arm. Unrecognized new breakaways do not inherit imperial recognition.

Outcomes include time under one ruler, first unification, subsequent fragmentation and reunification, and first-dynasty durability after the scripted succession test. The low-recognition fragmentation diagnostic applies a model threshold of 0.5. The number of gains by recognized rulers is a descriptive marker, not a separately modeled defection process. The thresholds, response coefficients and tax coefficients are exploratory and are not estimated historical values.

The regional summaries and seed-level endpoints are in `legitimacy-results/`. `paired-contrasts.csv` compares matched seeds at constant region and pressure pattern. `legitimacy-comparison.png` shows mean unified time and fragmentation counts.
