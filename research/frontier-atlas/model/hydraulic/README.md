# European hydraulic-cooperation experiment

## Run

```sh
python -m pip install -r hydraulic/requirements.txt
python hydraulic/experiment.py --draws 32
python hydraulic/summarize.py
```

After rebuilding the catchment table from the upstream inputs, the run requires no browser or network access. It aggregates a real geographic raster into catchment agents and uses NumPy/SciPy for the simulation. It is separate from the earlier Mesa fiscal-viability experiment.

## Geographic inputs

- [HydroBASINS Europe, level 6, standard v1c](https://data.hydrosheds.org/file/hydrobasins/standard/hybas_eu_lev06_v1c.zip) supplies catchment geometry, area, upstream drainage area, outlets, and directed downstream connections. Regions are clipped by catchment center to longitudes 25°W–42°E and latitudes 34°N–72°N. Boundary-crossing links outside the selected units are unavailable. Catchments without any valid 10 arc-minute cell center are omitted. Some coastal units aggregate drainage not belonging to the same river.
- [WorldClim 2.1 elevation](https://geodata.ucdavis.edu/climate/worldclim/2_1/base/wc2.1_10m_elev.zip) and [bioclimatic grids](https://geodata.ucdavis.edu/climate/worldclim/2_1/base/wc2.1_10m_bio.zip) supply elevation, annual mean temperature and annual precipitation. The climate data summarize 1970–2000. The model's farm index combines temperature, rainfall, elevation and within-catchment relief. It is a transparent proxy for relative productive potential. Crop yields, soils, vegetation, minerals, historic discharge and the locations of historical waterworks or ports are outside this model.
- Natural Earth land outlines are used for cartographic context in the output map. Land transport is proxied by distance between near neighbors; river transport uses a link and endpoint elevation-gradient proxy. The model has no coastal shipping or transportation across engineered canals.

To rebuild the catchment table, unpack the HydroBASINS archive and WorldClim elevation, BIO1 and BIO12 TIFFs into one directory. Run `python hydraulic/prepare.py /path/to/unpacked/files`. The code samples raster-cell centers inside polygons and reports how many valid cells informed each catchment.

## Experiment

The simulation starts with one community per catchment, without inherited states or agreements. Communities share the same decision rules. A project can provide local protection, trade benefits for neighboring communities, or modeled flood protection for a downstream neighbor. Potential partners include near neighbors across basin boundaries. For directed river links a portion of downstream flood loss is avoidable, scaled by upstream drainage area and the number of incoming links. Trade remains enabled when that flood benefit is removed. Construction costs, dues, the strength of the spillover, and baseline trade value vary across draws. These parameters are exploratory.

- **Local spending** permits local flood protection. It does not finance joint projects.
- **Federated spending** permits voluntary agreements, including across basins. Endpoints can transfer project costs between themselves. Both parties must be able to finance their share from their own budgets and each must expect benefits at least as large as its payment. Existing agreements avoid the 28% setup premium. Agreements can lapse and subsequently resume. An agreement network is a connected component of active bilateral projects, not an authority with jurisdiction over its members.
- **Pooled spending** gives one treasury access to all existing dues and finances local projects before shared projects. It uses the same project costs and ranks shared projects by expected net benefit. This is a fiscal-pooling comparison using a greedy rule. It abstracts from enforcement and political costs and does not model how an empire forms.

Each seed runs all three institutions under four scenarios: unshuffled geographic inputs, farm potential shuffled within 3°C bands, downstream protection removed, and both interventions. The shuffle holds continental aggregate productive endowment constant after scaling for catchment area. Parameter draws, pairwise proximity, river connections and annual storm shocks are paired across arms. A common three-year shock reduces both harvests and contribution budgets by 45% in years 12–14. Project decisions can use that year's harvest and budget but do not observe that year's sampled storm severity. The comparison uses year 11 as the pre-shock reference. Link retention matches endpoint pairs, including links that lapsed and returned.

The locations of active agreements, their scale, and recovery are outcomes. Direction of the hydraulic externality, feasibility of partnerships, the financing rules, and the reduction in renewal costs are inputs. Because river links also receive a transport premium, basin alignment can exist with no flood spillovers. The spillover contrast measures the increment above that baseline.

## Results files

- `results/agreements.png` shows the four voluntary-agreement maps for seed 7 before the shock.
- `results/summary.csv` summarizes all policy/arm combinations, including within-basin links and recovery.
- `results/paired-contrasts.csv` gives differences within each draw before aggregating, including the sign counts.
- `results/paired-years.csv` contains the full yearly outcomes.

These experiments test mechanisms in a model with actual physical networks and constructed economic inputs. There is no historical calibration, holdout, or validation of institutions against observed European states.
