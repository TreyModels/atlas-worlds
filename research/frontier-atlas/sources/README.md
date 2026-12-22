# Original paper and geographic inputs

The replication targets Chiu Yu Ko, Mark Koyama, and Tuan-Hwee Sng, *Unified China and Divided Europe*, June 2014, Center for Economic Institutions Working Paper No. 2014-7. The Appendix A.1, A.3, and A.6 references refer to that version.

- [Download the exact original working paper from Hitotsubashi University](https://hit-u.repo.nii.ac.jp/record/2057398/files/wp2014-7.pdf)
- [Public repository record](https://hit-u.repo.nii.ac.jp/records/2057398)
- [Published article, International Economic Review 59(1), 285–327](https://doi.org/10.1111/iere.12270)

From this project directory, use `bash sources/fetch-original.sh` to put the original PDF in `sources/wp2014-7.pdf` and verify it against the reviewed copy. The university record did not establish a redistribution license for the PDF.

## Geographic inputs

- [Natural Earth](https://www.naturalearthdata.com/downloads/110m-physical-vectors/110m-land/): the public-domain 1:110m land layer used for display and the historical-seat grid is in `model/data/`.
- [HydroBASINS](https://www.hydrosheds.org/products/hydrobasins): use the standard v1c level-six files for [Europe](https://data.hydrosheds.org/file/hydrobasins/standard/hybas_eu_lev06_v1c.zip) and [Asia](https://data.hydrosheds.org/file/hydrobasins/standard/hybas_as_lev06_v1c.zip). See the [HydroSHEDS license and attribution terms](https://data.hydrosheds.org/file/technical-documentation/HydroSHEDS_TechDoc_v1_4.pdf). © World Wildlife Fund, Inc. (WWF) and its licensors. All rights reserved. Source attribution: HydroSHEDS and HydroBASINS, Lehner and Grill (2013).
- [WorldClim 2.1](https://www.worldclim.org/data/worldclim21.html): use the 10 arc-minute [elevation](https://geodata.ucdavis.edu/climate/worldclim/2_1/base/wc2.1_10m_elev.zip) and [bioclimatic](https://geodata.ucdavis.edu/climate/worldclim/2_1/base/wc2.1_10m_bio.zip) archives. The generator uses BIO1, BIO12, and elevation. See Fick and Hijmans (2017).

Download the archives from their upstream providers under the applicable source licenses. The branch includes the derivation code and analytical outputs. It omits raw rasters, shapefiles, and the per-catchment source extracts. Rebuild the two catchment tables locally before replaying the geographic simulations.
