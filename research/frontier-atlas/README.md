# Frontier Atlas research package

The study compares mechanisms of consolidation and fragmentation on China and Europe study maps. Pairing and an independent seed block improve internal verification. The results are exploratory synthetic scenarios without historical calibration.

- [Working paper](paper/paper.pdf) · [Markdown source](paper/paper.md)
- [Full code appendix](paper/source-appendix.md) · [Output index](paper/archive-index.csv)
- [Original working paper and input sources](sources/README.md)
- [Astra review brief](ASTRA_REVIEW.md)
- [Model source and archived results](model/README.md)

## Reproduce

Run these commands from this project directory. Python 3.12 and a C compiler were used. Install the dependencies using `python -m pip install -r model/requirements.txt -r model/hydraulic/requirements.txt`.

```sh
python model/reproduce_paper.py
python model/audit_equilibrium.py
python model/grid_atlas.py --draws 24 --seed 7
```

Fetch the original paper with `bash sources/fetch-original.sh`. Rebuild the local catchment inputs by unpacking the upstream shapefiles, sidecars and three TIFFs listed in [sources](sources/README.md) into one directory, then running:

```sh
python model/hydraulic/prepare.py /path/to/unpacked --region europe
python model/hydraulic/prepare.py /path/to/unpacked --region china
```

The geographic simulations write new outputs in the packaged model directory. Use a separate copy to preserve archived outputs during comparisons.

| Study | Commands with the prefix `python model/hydraulic/` |
|---|---|
| Hydraulic cooperation | `experiment.py`, then `summarize.py` |
| Polity starts and 2,000-year runs | `polity_experiment.py`, `polity_summary.py`, then `polity_long.py` |
| Two-state rivalry and alliances | `alliance_experiment.py` |
| Crises and breakaways | `crisis_experiment.py`, then `crisis_stress.py` |
| Hard borders and overlapping control | `control_experiment.py`, then `control_summary.py` |
| Consolidation and separate hazards | `cascade_experiment.py --region china` and again with `--region europe`, then `cascade_summary.py`, `cascade_hazards.py` |
| Geography and new-seed stress | `cascade_geography.py --region china` and again with `--region europe`, then `geography_summary.py`. Repeat both region commands with `geography_stress.py`, then run `geography_stress_summary.py`. |
| Recognition and dynastic turnover | `legitimacy_experiment.py --region china` and again with `--region europe`, then `legitimacy_summary.py`. |
| Captured revenue and damage | `spoils_experiment.py --region china` and again with `--region europe`, then `spoils_summary.py`. |

Open `model/index.html` alongside its asset files for the earlier synthetic web model. The Python simulations run independently.

## Build the paper

```sh
python paper/build_appendix.py
cd paper
pandoc paper.md --from=markdown+raw_tex --pdf-engine=xelatex -o paper.pdf
```

The main PDF carries the argument, equations, and literature-to-code crosswalk. The separate electronic appendix contains the full source listings. Atlas Worlds licensing applies to its original material. Third-party data and papers retain their upstream terms.
