# Preparing the authors' full-world inputs

`prepare_inputs.py` reads the archived World5_Nodta SHP records in their physical record order, without projection, polygon repair or spatial simplification. Each polygon's rings lose the first closing vertex, matching the SpatialPolygons path of historical `spdep::poly2nb`. `prepare_inputs.R` invokes the unchanged `poly_loop2` C kernel from CRAN spdep1.1-3, together with its unchanged bounding-box search helper and a verbatim copy of its nested index constructor. R's `foreign::read.dbf` reads the archived World5.dbf attributes using the same function as Start.R.

This avoids installing the entire sf/GDAL plotting stack. It does not substitute a geometric shared-edge test: historical rook contiguity means more than one vertex-pair match within `sqrt(.Machine$double.eps)`. Modern GIS boundary intersection need not return the same graph.

The archive does not pin spdep, rgdal or sp versions. Spdep1.1-3 is a documented2019 historical implementation, not an assertion about which package version generated the authors' published results. Reading raw SHP preserves record and coordinate order; reversing a closed ring or removing its other duplicate endpoint leaves the vertex multiset unchanged. Non-neighbor metadata attached to an R `nb` object are not used by Maincode.R.

The `polypoly.c` file was also checked against archived spdep1.1-5 and1.1-11; all three are byte-identical, with SHA256 `25289a69ba2869e2e6f6d2d9f2fcbcae06416afa5da3c8cab1386196b8678cf2`. This checks kernel stability across those versions, not the complete historical R/GIS environment. Results are in `inputs/kernel-version-check.json`.

An independent Python implementation counts cross-polygon vertex pairs within the same tolerance using scipy's cKDTree. Every complete ordered neighbor list must match the original C output before the final graph is written. Original C output sorts each list numerically. Empty lists become blank lines, matching Start.R's conversion from the package's zero sentinel to integer(0).

Validation completed for all65,641 polygons and189,350 undirected land edges. The World5 and World5_Nodta SHP bytes are identical, so geometry row order is shared across the attribute and geometry archives. Final RDS attributes also pass R `identical()` against a fresh `foreign::read.dbf` of the original DBF, preserving binary double values and R column types. Final sizes and SHA256 hashes are recorded in `inputs/INPUTS-READY.json`. The wrapper can use the RDS directly to avoid a CSV round trip.

Reproduction from the repository root:

```bash
/Users/treymenefee/code/ooa-coast-vs-herds/.venv/bin/python research/frontier-atlas/fractured-land-remeasurement/prepare_inputs.py
```

The Python path is a local environment with numpy and scipy; any compatible Python environment providing those packages can run this script. The native C kernel can then be compiled from the writable runtime-library directory:

```bash
cd research/frontier-atlas/fractured-land-remeasurement/runtime-library
R CMD SHLIB polypoly.c
```

Return to the repository root and run:

```bash
Rscript research/frontier-atlas/fractured-land-remeasurement/prepare_inputs.R
```

The final wrapper inputs are `inputs/attributes.csv` and `inputs/land-neighbors.txt`, one row or line per polygon, with one-based numeric neighbor IDs. `preparation.json` records the tolerance, historical source URL and source tarball hash. `authors-inputs.rds` also preserves the original R attribute types, land lists, sea-table subset, combined adjacency and isolated-cell IDs. The combined list appends sea neighbors with the authors' `unique(c(land, sea))` expression; sea CSV order is retained. The maximum sea distance is6, matching Start.R.

The raw DBFs, vertex table, independent comparison graph and RDS bundle are reproducible intermediates and gitignored within inputs. The runtime-library contains the unchanged GPL-licensed upstream C/R sources and local compiled library; it is an environment artifact, not part of the authors' archive. No archived file is changed, and no original transition or model parameter is replaced by this preparation.
