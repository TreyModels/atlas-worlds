# Frontier Atlas, version one

Open `index.html` locally with its neighboring files, or run `python3 -m http.server 3000` from this directory. There are no package or network dependencies.

The interactive model uses paired draws to compare one empire with two states. The one-dimensional reference reproduces the paper's one-sided imperial spending formula (Proposition 1) and its no-threat two-state investment and capital separation (Appendix A.3, Lemma 1). The spatial experiment uses fixed territorial halves and the analytical competition floor. The two-state spatial game is therefore a reduced-form extension. See the assumptions panel for the simulation rules.

Synthetic landscapes and seeds are reproducible. The grid reports paired scenario means. Cost includes the spending required to reach the coverage target even when it exceeds available revenue. Coverage displays what that spending would buy. Viability checks whether each ruler can finance its required investment from its tax base.

## Python / Mesa geographic experiment

```sh
python -m pip install -r requirements.txt
python grid_atlas.py --draws 24 --seed 7
```

Run this without a browser. Mesa owns a non-toroidal grid of stationary land-cell agents. A paired solve evaluates an empire and multiple jurisdictions simultaneously on each sampled geography. The output includes four PNGs, the per-draw scenario table, and a cell table for the first draw of each geography.

The 1.25° grids use [Natural Earth 1:110m land](https://www.naturalearthdata.com/downloads/110m-physical-vectors/110m-land/). The hand-entered coordinates in [anchors.csv](data/anchors.csv) are approximate modern coordinates of selected seats around 1750. China uses seats associated with the Qing provinces as anchors and excludes much of the wider empire. Europe uses a sample of state seats, so several smaller polities are omitted. A nearest-seat raster with a distance cutoff provides illustrative catchments. Historical boundary polygons, exclaves, and land ownership can differ substantially from these catchments. Fragmented China and a unified Europe are counterfactual runs, and Beijing is a candidate seat for the unified China run.

### What maps to the working paper?

| Paper quantity | Implementation or required evidence |
|---|---|
| Capital locations and political jurisdictions | Geocoded reference seats. The empire chooses among them, the fragmented arrangement uses several. Territories are approximated by nearest seat and fixed through the simulation. Historical boundary polygons are still needed. |
| Frontier location, intensity Λ, direction, attenuation α | North/east/south/west envelopes on both geographies, with paired intensity and concentration scenarios. These are experimental directions, without reconstructed frontier pressure, conflict dates, or event intensities. Attenuation is sampled. |
| Distance loss β and cost θ | Sampled coefficients. Distance is latitude-adjusted straight-line distance. Historical travel times, rivers, terrain friction, shipping and time-varying logistics are absent. |
| Population and taxable resources | Area-weighted synthetic population and a common sampled tax rate. Cell weights and implied tax bases are exported. The paper assumes a uniform population on a line. Historical population and real tax bases are still needed. |
| Investment, protection threshold δ, and net revenue | Investment is solved for a sampled population threshold. Costs are quadratic and scaled by jurisdiction population. Viability requires every jurisdiction to cover its spending from its own tax base. Coverage at required spending is reported even in over-budget cases. |
| Competitive investment and endogenous border | A sampled competition surcharge on each fragmented jurisdiction's tax base. The paper determines investment and borders jointly in a two-state game. |
| Blocking, damages, population change | The Mesa extension uses additive attenuated exposure. It omits the paper's blocking rule, realized damages, disposable income, fertility, and population dynamics. |

Historical calibration could begin with the paper's tax benchmark years (1700, 1750, 1780), conflict catalogue (1400–1800), and separately dated boundary and population sources. The 1750 snapshot serves as a geographic starting point. A separate ancient experiment would be needed for Qin unification and Rome.

Sources: [Ko, Koyama & Sng, working paper §§3–4 and Appendix A](https://hit-u.repo.nii.ac.jp/record/2057398/files/wp2014-7.pdf) and [Natural Earth land GeoJSON](https://github.com/nvkelso/natural-earth-vector/blob/master/geojson/ne_110m_land.geojson).

## Replicating the published numerical example

Run `python reproduce_paper.py` with standard Python. It checks the June 2014 working paper's Appendix A.6 against its printed precision. The paper's two-state damage result follows from the stated quadratic strength and first-blocking-point integral. For the empire, flooring local strength at zero and integrating up to the rebate-adjusted cutoff recovers the published value. Those choices are an inferred convention for reproducing the number. Directly applying the printed physical-blocking equation without the floor gives a different magnitude. The script reports both comparisons. Both produce the same ordering in this example.

This benchmark covers Appendix A.6. It does not reproduce the full set of analytical propositions or the historical figures.
