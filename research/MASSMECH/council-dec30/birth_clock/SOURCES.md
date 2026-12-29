# What year of birth corresponds to a pupil’s recorded age?

The [February 2026 UIS background document, p. 51](https://download.uis.unesco.org/bdds/202602/UIS%20-%20Data%20Release%20Background%20Doc%20-EN-Feb%202026.pdf#page=51) identifies the 1 January population series from World Population Prospects 2024 as its international source. Some systems use national series. The [UN methodology](https://population.un.org/wpp/assets/Files/WPP2024_Methodology.pdf#page=15) explains how estimates of fertility and mortality enter cohort estimates. The two sources can share a demographic reconstruction.

If the date of the population count is 1 January 2010, children aged six at that date generally had their sixth birthday during 2009. They were born in 2003. Subtracting six from 2010 gives 2004, the year of birth for children turning six during 2010. A school's entry cutoff can differ from either convention.

The [earlier script](../../eight-studies/04/analysis.py) uses births in years t−a through t−a−d+1 for a stage that starts at age a and lasts d years. We need to check the reference date of the population series before comparing shifts in birth totals and pupils. The difference between resident population and an earlier birth count can also reflect deaths, migration, revisions and measurement error.

## Replication inputs

Use the [UN population by single age on 1 January](https://population.un.org/wpp/assets/Excel%20Files/1_Indicator%20%28Standard%29/CSV_FILES/WPP2024_Population1JanuaryBySingleAgeSex_Medium_1950-2023.csv.gz), the [February 2026 OPRI archive](https://download.uis.unesco.org/bdds/202602/OPRI.zip) and the existing [annual national counts](../../eight-studies/04/data/annual.csv). The population file covers both sexes combined in thousands. The local extracts use only national aggregates.

```sh
curl -fLsS 'https://population.un.org/wpp/assets/Excel%20Files/1_Indicator%20%28Standard%29/CSV_FILES/WPP2024_Population1JanuaryBySingleAgeSex_Medium_1950-2023.csv.gz' -o january.csv.gz
curl -fLsS 'https://download.uis.unesco.org/bdds/202602/OPRI.zip' -o OPRI.zip
```

For the February release, the population label follows POPULATION DATA in the Data Status field for data reporting. The source field alone describes who supplied the education data. In the November release the two labels can occupy the source field together. Reusing one parser across these releases can miss the population source.

To reproduce the coverage check, run `python3 -B preflight.py OPRI.zip january.csv.gz ../../eight-studies/04/data/annual.csv >preflight.txt`. It requires a positive population and positive recorded entry age and duration plus a UN population report at each nominal age for the preceding, current and following years. These checks establish availability only. The report makes no comparison of values across the two sources.
