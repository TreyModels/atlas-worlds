#!/bin/sh
set -eu
d="$HOME/overnight-research-local/school-infrastructure"
mkdir -p "$d"
curl -fLsS 'https://api.worldbank.org/v2/country/all/indicator/SH.IMM.IDPT?format=json&source=2&per_page=25000' -o "$d/SH.IMM.IDPT.json"
