# Which birth years correspond to the resident age band?

This audit follows a reading of [Study 04](../../eight-studies/04/analysis.py), the earlier results and the [population sources](SOURCES.md). Only availability and labels have been checked against the new UN file. Its single-age values have not been matched yet. Use the six files listed in INPUTS.sha256. No pupil outcomes enter the audit.

## Reproduce the original dates

First reconstruct the archives' original histories for 2000–19. Select the systems where the primary row has lower fertility in 2019 than 2000. At each school level require a complete positive population series and unchanged positive integer entry age a and duration d. Use all d birth years ending with t−a in year t. Require complete birth data in every year used. No padding. Reproduce both strict thresholds, below 95% and below 100% of the corresponding 2000 amount. Find the first year from 2001 through 2018 when the value and the following year's value lie below that threshold. Keep 2020 solely as the archive code for no confirmed crossing. Audit all old dates, including resident dates. Show discrepancies, if any, before interpreting alternatives.

## Verify which January matches

On every eligible system, level and year of the full 110-system input extract, add the UN population at ages a through a+d−1 separately for the January before, the same January year, and the January after t. Use the single-age totals for both sexes, converted from thousands. Require complete annual age groups. Show exact matches and matches within one person per age in the sum, all competing matches, source and missing fields. Use the archived OPRI metadata to distinguish UN, national and Eurostat denominators. A verified history requires the UN source in all 20 years and exactly one common offset that passes the tolerance on every date. A match to another source does not certify its convention.

If the verified January is t+k, the latest birth year is t+k−a−1. For example, at the beginning of 2019 most children aged six were born in 2012. Rebuild the birth total for every date including the baseline. Check that the oldest required birth year is available. Use the new convention for verified histories only. No selection by closeness to crossing dates. If none verify, report that failure and stop without dating alternatives.

## Show what changes

Compare the original and verified calendars in the same verified histories. As a separate sensitivity, if same-year January is verified in a majority of all original histories at a level, apply that convention to all complete original histories at that level. Explicitly identify this as an assumption outside the verified set. Report each threshold separately, birth and population crossings, both, neither, one-sided, and both within two years. Show both gains and losses in close dates, including cases where a date becomes censored or becomes observable. Show Jamaica because it was named in Study 04. Keep every case. No test of independent replications or inference about entry rules, survival, migration or school demand. Stop after this audit.
