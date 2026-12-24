# Historical road coverage acquisition

World Bank API default source returned sourceid 11 (Africa Development Indicators), last updated 2013-02-22, not a global WDI series. Three complete API responses are saved alongside `roads_long.csv` (iso3, name, year, indicator, value). Page counts: one each. Counts include regional aggregates and blank ISO codes; filter explicitly. No rows were imputed.

| Code | Meaning | Nonmissing rows, including aggregates | Actual range in downloaded response |
|---|---|---:|---|
| IS.ROD.TOTL.KM | total road network km | 634 | 1990–2010 |
| IS.ROD.PAVE.ZS | paved length as percent of total length | 602 | 1990–2010 |
| IS.ROD.DNST.K2 | road network km per 100 sq km land | 138 | 2001–2010 |

API pattern: https://api.worldbank.org/v2/country/all/indicator/IS.ROD.PAVE.ZS?format=json&per_page=20000 ; change code to obtain other files. The API-selected ADI data require further source-specific attribution and license review before redistribution. Road categories and completeness vary by country and year, especially minor rural roads. Paved share is not paved density; derive the latter only from aligned same-year same-network total density and paved percentage, and flag as derived. Rural accessibility cannot be inferred from road length alone.

World Bank [indicator glossary](https://databank.worldbank.org/metadataglossary/world-development-indicators/series/IS.ROD.PAVE.ZS) describes paved roads including bituminous, concrete and cobblestone surfaces, with country reporting limitations. The [Rural Access Index](https://datacatalog.worldbank.org/search/dataset/0038250/rural-access-index-rai) is the share of rural people within 2 km of an all-season road, not a road-density measure; the catalog marks it public, but licensing and temporal comparability need verification. [IRF World Road Statistics](https://worldroadstatistics.org/data-warehouse/) offers the latest six years free, older 2000–2024 data paid, so no purchase was made. Historical WDI vintages and national yearbooks remain candidates; no pre-1990 anchor was acquired here. No matrix run was performed.
