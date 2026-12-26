#!/bin/sh
set -eu
target="$HOME/overnight-research-local/school-infrastructure"
mkdir -p "$target"
for key in EG.ELC.ACCS.ZS SH.MED.BEDS.ZS SH.MED.PHYS.ZS SH.MED.NUMW.P3; do
 curl -fLsS "https://api.worldbank.org/v2/country/all/indicator/$key?source=2&format=json&per_page=25000" -o "$target/$key.json"
done
curl -fLsS 'https://data.unodc.org/datareport/cjs-personnel?submitted=1&unitofmeasurement%5B0%5D=Rate%20per%20100%2C000%20population&year_start=1990&year_end=2024&download=csv' -o "$target/cjs-rates.csv"
curl -fLsS 'https://rplumber.ilo.org/data/indicator/?id=EMP_TEMP_SEX_ECO_NB_A&format=.csv&lang=en&type=code' -o "$target/ilo_activity"
